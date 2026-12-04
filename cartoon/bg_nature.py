"""Nature theme pack for bgkit (soft shaded flat 2D, no outlines). Every theme: 2 arrangements (+ mirrored).

    forest          tall pines + a big hollow oak; owl, squirrel, rabbit / deer, hedgehog; sunbeams; glowing mushrooms at night
    autumn_woods    orange/red/yellow trees, falling leaves, leaf piles, geese flying south; swing / wheelbarrow + fence
    jungle          giant tree with a swinging monkey, toucan, palms / lily pond with a hopping frog, snake, banana tree
    mountain_lake   snowy peaks reflected in a lake; dock + rowboat + ducks / log cabin + canoe; fish jumping
    river_bridge    river with a wooden arched footbridge + willow / stone bridge + watermill with a turning wheel
    waterfall       cliff waterfall into a pool with mist + rainbow / twin falls; fish, dragonflies, ferns
    flower_field    tulip rows + giant sunflowers + bee skep / lavender hills + hot-air balloons + lone tree
    pumpkin_patch   scarecrow + crow + corn + pumpkin wagon / hay stack + farm stand + barn; jack-o-lanterns glow at night
    orchard         apple orchard with ladder, baskets, falling apples / cherry blossom orchard with beehives and petals
    campsite        A-frame tent + campfire + lantern / teardrop camper + dome tent + string lights; smoke, sparks
    desert_oasis    dunes, palm-lined oasis, cacti, walking camel, meerkats / mesas, tent with lantern, lizard, tumbleweed

All of a theme's own drawing is done in un-mirrored coordinates and added with A(k, layer, svg), which flips it for
the mirrored layouts (k.mirror) -- the same result as k.X() on every x, including the motion inside.
"""
import math
import bgkit
from bgkit import mix, grad, wave_path


# ============================================================================================ plumbing
def A(k, layer, svg):
    """add svg drawn in un-mirrored coordinates; mirrored layouts get it flipped about x = 960"""
    if k.mirror:
        svg = f'<g transform="matrix(-1 0 0 1 1920 0)">{svg}</g>'
    if layer == "front":
        svg = front_tint(k, svg)
    k.add(layer, svg)


def front_tint(k, svg):
    """the kit's day/night tint sits below the front layer, so darken our foreground props ourselves"""
    f = {"night": "brightness(0.42) saturate(0.75)", "sunset": "brightness(0.9) sepia(0.18)", "morning": "sepia(0.08)"}.get(k.time, "")
    if k.weather == "rain":
        f += " brightness(0.85)"
    elif k.weather == "cloudy":
        f += " brightness(0.95)"
    return f'<g style="filter:{f.strip()}">{svg}</g>' if f.strip() else svg


def G(x, y, s, inner, gid=None, flip=False):
    sc = f"scale({-s:.3f} {s:.3f})" if flip else f"scale({s:.3f})"
    body = f'<g id="{gid}">{inner}</g>' if gid else inner
    return f'<g transform="translate({x:.1f} {y:.1f}) {sc}">{body}</g>'


def nrep(t0, t1, d):
    return int((t1 - t0) / d) + 1


def yoyo(k, sel, props, d, delay=0.0, ease="sine.inOut", start=None):
    def fn(st, t0, t1):
        if start:
            st.tw(sel, dict(start), t0, "set")
        st.tw(sel, dict(props, duration=d, yoyo=True, repeat=nrep(t0, t1, d), ease=ease), t0 + delay)
    k.anim(fn)


def swing(k, gid, ang, origin, d, phase=None):
    """symmetric rotation -ang..+ang about origin (local coords); phase drawn now (build time)"""
    if k.weather == "windy":
        ang *= 1.8
        d *= 0.7
    ph = k.rnd.uniform(0, d * 0.6) if phase is None else phase
    yoyo(k, f"#{gid}", {"rotation": ang, "svgOrigin": origin}, d, ph, start={"rotation": -ang * 0.3, "svgOrigin": origin})


def flow(k, sel, speed):
    """continuous dash flow (stroke-dasharray set on the element)"""
    k.anim(lambda st, t0, t1: st.tw(sel, {"strokeDashoffset": -speed * (t1 - t0 + 1), "duration": t1 - t0 + 1, "ease": "none"}, t0))


def spin(k, sel, deg_per_s, origin="0 0"):
    k.anim(lambda st, t0, t1: st.tw(sel, {"rotation": deg_per_s * (t1 - t0 + 1), "svgOrigin": origin, "duration": t1 - t0 + 1, "ease": "none"}, t0))


def every(k, period, offset, fn):
    """fn(st, t) called at t0+offset, then every period seconds"""
    def run(st, t0, t1):
        t = t0 + offset
        while t < t1:
            fn(st, t)
            t += period
    k.anim(run)


def wet(k):
    return k.weather in ("rain", "snow")


def sunny(k):
    return not k.night and k.weather in ("clear", "windy")


def glow(k, x, y, r, col="#ffd86a", op=0.35, flicker=False):
    """soft radial glow in the lights layer (above the night tint)"""
    gid = k.id("gw")
    k.defs_add(f'<radialGradient id="{gid}G"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/>'
               f'<stop offset="0.45" stop-color="{col}" stop-opacity="{op * 0.45:.3f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
    if flicker:
        d = 0.18 + k.rnd.uniform(0, 0.12)
        yoyo(k, f"#{gid}", {"opacity": 0.6, "scale": 0.92, "transformOrigin": "50% 50%"}, d, ease="sine.inOut")
    return f'<circle id="{gid}" cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="url(#{gid}G)"/>'


# ============================================================================================ scenery pieces
def far_pines(k, y, cols, n_rows=2, h=(90, 150), snowtips=None, x0=-40, x1=1960):
    """rows of small rounded pines along a horizon line"""
    snowtips = k.weather == "snow" if snowtips is None else snowtips
    out = ""
    for j in range(n_rows):
        c = cols[j % len(cols)]
        x = x0 + j * 37
        yy = y + j * 26
        while x < x1:
            hh = k.rnd.uniform(*h) * (1 - 0.12 * j) * (1.0 if k.rnd.random() < 0.6 else 0.7)
            w = hh * k.rnd.uniform(0.3, 0.4)
            out += (f'<path d="M{x:.0f} {yy - hh:.0f} Q{x - w * 0.5:.0f} {yy - hh * 0.4:.0f} {x - w:.0f} {yy:.0f} L{x + w:.0f} {yy:.0f} '
                    f'Q{x + w * 0.5:.0f} {yy - hh * 0.4:.0f} {x:.0f} {yy - hh:.0f}z" fill="{c}"/>')
            if snowtips:
                out += f'<path d="M{x:.0f} {yy - hh:.0f} Q{x - w * 0.2:.0f} {yy - hh * 0.75:.0f} {x - w * 0.36:.0f} {yy - hh * 0.6:.0f} Q{x:.0f} {yy - hh * 0.68:.0f} {x + w * 0.36:.0f} {yy - hh * 0.6:.0f} Q{x + w * 0.2:.0f} {yy - hh * 0.75:.0f} {x:.0f} {yy - hh:.0f}z" fill="#f4f8ff"/>'
            x += w * k.rnd.uniform(0.7, 1.5)
        out += f'<rect x="{x0}" y="{yy - 2}" width="{x1 - x0}" height="{1080 - yy}" fill="{c}"/>'
    return out


def far_blobs(k, y, cols, r=(40, 75), step=1.15):
    """row of round tree tops (several colours mixed) along a horizon"""
    if k.weather == "snow":
        cols = [mix(c, "#e4ecf6", 0.8) for c in cols]
    out = ""
    x = -60
    i = 0
    while x < 1990:
        rr = k.rnd.uniform(*r)
        out += f'<circle cx="{x:.0f}" cy="{y - rr * 0.55:.0f}" r="{rr:.0f}" fill="{cols[i % len(cols)]}"/>'
        x += rr * step
        i += 1 + (k.rnd.random() < 0.4)
    return out + f'<rect x="-60" y="{y - 4}" width="2040" height="{1084 - y}" fill="{cols[0]}"/>'


def pine(k, x, y, s=1.0, cols=("#2e9a5a", "#4cba74", "#1f7244"), sway=True):
    gid = k.id("pn")
    c, lt, dk = cols
    snow = k.weather == "snow"
    tiers = ""
    for i in (2, 1, 0):
        a = -430 + i * 120
        b = a + 165 + i * 8
        w = 82 + i * 44
        m = a + (b - a) * 0.55
        tiers += (f'<path d="M0 {a} Q{-w * 0.32:.0f} {m:.0f} {-w} {b} Q{-w * 0.5:.0f} {b + 18} 0 {b + 8} Q{w * 0.5:.0f} {b + 18} {w} {b} Q{w * 0.32:.0f} {m:.0f} 0 {a}z" fill="{c}"/>'
                  f'<path d="M0 {a} Q{-w * 0.32:.0f} {m:.0f} {-w} {b} Q{-w * 0.6:.0f} {b + 14} {-w * 0.3:.0f} {b + 12} Q{-w * 0.2:.0f} {m:.0f} 0 {a}z" fill="{lt}" opacity="0.55"/>'
                  f'<path d="M0 {a} Q{w * 0.32:.0f} {m:.0f} {w} {b} Q{w * 0.5:.0f} {b + 18} {w * 0.12:.0f} {b + 9} Q{w * 0.25:.0f} {m:.0f} 0 {a}z" fill="{dk}" opacity="0.45"/>')
        if snow:
            tiers += (f'<path d="M0 {a} Q{-w * 0.22:.0f} {a + 40} {-w * 0.42:.0f} {a + 66} Q{-w * 0.2:.0f} {a + 52} {-w * 0.05:.0f} {a + 66} Q{w * 0.15:.0f} {a + 50} '
                      f'{w * 0.42:.0f} {a + 64} Q{w * 0.22:.0f} {a + 40} 0 {a}z" fill="#ffffff"/>'
                      f'<path d="M{-w} {b} Q{-w * 0.5:.0f} {b + 18} 0 {b + 8} Q{w * 0.5:.0f} {b + 18} {w} {b} Q{w * 0.5:.0f} {b + 4} 0 {b - 6} Q{-w * 0.5:.0f} {b + 4} {-w} {b}z" fill="#f2f6ff"/>')
    body = f'<rect x="-15" y="-50" width="30" height="56" rx="6" fill="#8a5a34"/><rect x="2" y="-50" width="13" height="56" fill="#6a4226"/><g id="{gid}">{tiers}</g>'
    if sway:
        swing(k, gid, 1.2, "0 -20", 2.6 + k.rnd.uniform(0, 0.8))
    return G(x, y, s, body)


def big_oak(k, x, y, s=1.0, cols=("#4fae3c", "#5fc24a", "#3c9230"), hole=True, branch=None):
    """a big framing tree: thick trunk with roots running off the top of the frame, leafy crown at the top.
    branch: +1 / -1 a long side branch at y=-560 pointing right / left"""
    snow = k.weather == "snow"
    c, lt, dk = cols
    if snow:
        c, lt, dk = "#e8f0fa", "#ffffff", "#ccd8e8"
    tr, trd, trl = "#8a5a34", "#6e4426", "#a87048"
    body = (f'<path d="M-80 0 Q-140 6 -190 24 Q-120 -4 -78 -40 Q-60 -400 -82 -1000 L86 -1000 Q66 -400 80 -40 Q124 -4 196 22 Q140 8 84 0 Q20 -14 -80 0z" fill="{tr}"/>'
            f'<path d="M30 -1000 L86 -1000 Q66 -400 80 -40 Q124 -4 196 22 Q140 8 84 0 Q40 -6 30 -10 Q50 -400 30 -1000z" fill="{trd}" opacity="0.8"/>'
            f'<path d="M-50 -1000 L-20 -1000 Q-36 -500 -30 -120 Q-46 -500 -50 -1000z" fill="{trl}" opacity="0.6"/>'
            f'<ellipse cx="-22" cy="-230" rx="12" ry="18" fill="{trd}"/><ellipse cx="-20" cy="-228" rx="6" ry="10" fill="#4a2a16"/>'
            f'<ellipse cx="26" cy="-650" rx="10" ry="15" fill="{trd}"/>')
    if hole:
        body += ('<ellipse cx="0" cy="-470" rx="40" ry="56" fill="#4a2a16"/><ellipse cx="0" cy="-462" rx="30" ry="44" fill="#2e180c"/>'
                 '<path d="M-40 -470 Q0 -540 40 -470" fill="none" stroke="#a87048" stroke-width="10" stroke-linecap="round"/>')
    if branch:
        b = branch
        body += (f'<path d="M{b * 60} -600 Q{b * 250} -640 {b * 470} -720 L{b * 480} -690 Q{b * 260} -600 {b * 70} -530z" fill="{tr}"/>'
                 f'<path d="M{b * 70} -560 Q{b * 250} -610 {b * 476} -705" fill="none" stroke="{trd}" stroke-width="10" opacity="0.6"/>')
    gid = k.id("ok")
    crown = ""
    for (cx, cy, r, col) in ((-150, -900, 170, dk), (130, -930, 180, dk), (0, -1000, 200, c), (-260, -1010, 150, c), (260, -1030, 160, c),
                             (-80, -860, 120, c), (110, -850, 110, c), (-60, -960, 90, lt), (170, -990, 80, lt), (-230, -950, 70, lt)):
        crown += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}"/>'
    if branch:
        crown += "".join(f'<circle cx="{branch * bx}" cy="{by}" r="{r}" fill="{col}"/>' for bx, by, r, col in
                         ((470, -760, 80, dk), (430, -780, 60, c), (520, -790, 66, c), (480, -810, 40, lt)))
    swing(k, gid, 0.8, "0 -800", 3.2)
    return G(x, y, s, body + f'<g id="{gid}">{crown}</g>')


def rock(x, y, s=1.0, col="#a9a6c0", snow=False, moss=False):
    dk, lt = mix(col, "#2a2440", 0.3), mix(col, "#ffffff", 0.35)
    inner = (f'<path d="M-100 0 Q-114 -58 -62 -84 Q-10 -112 52 -92 Q106 -68 104 0z" fill="{col}"/>'
             f'<path d="M34 -94 Q106 -68 104 0 L24 0 Q64 -40 34 -94z" fill="{dk}" opacity="0.45"/>'
             f'<ellipse cx="-42" cy="-68" rx="30" ry="12" fill="{lt}" opacity="0.8" transform="rotate(-22 -42 -68)"/>'
             f'<rect x="-100" y="-6" width="204" height="8" rx="4" fill="#000" opacity="0.08"/>')
    if moss:
        inner += '<path d="M-96 -46 Q-70 -98 -10 -102 Q30 -100 40 -92 Q0 -84 -30 -70 Q-60 -56 -96 -46z" fill="#6cbf4a"/>'
    if snow:
        inner += '<path d="M-98 -42 Q-92 -98 -20 -106 Q52 -108 92 -58 Q40 -76 0 -70 Q-50 -66 -98 -42z" fill="#ffffff"/>'
    return G(x, y, s, inner)


def mushroom(x, y, s=1.0, cap="#ff4a4a", dots="#ffffff"):
    return G(x, y, s, f'<path d="M-14 0 Q-18 -30 -10 -44 L10 -44 Q18 -30 14 0z" fill="#fff4e0"/><path d="M-12 0 Q-14 -20 -8 -30" stroke="#e8d8c0" stroke-width="5" fill="none"/>'
                      f'<path d="M-50 -38 Q-46 -96 0 -98 Q46 -96 50 -38 Q0 -26 -50 -38z" fill="{cap}"/>'
                      f'<path d="M20 -92 Q46 -84 50 -38 Q36 -34 26 -33 Q36 -66 20 -92z" fill="#000" opacity="0.12"/>'
                      f'<circle cx="-22" cy="-66" r="9" fill="{dots}"/><circle cx="12" cy="-80" r="7" fill="{dots}"/><circle cx="28" cy="-54" r="6" fill="{dots}"/><circle cx="-4" cy="-50" r="5" fill="{dots}"/>')


def shrooms(k, x, y, s=1.0, cols=("#ff4a4a", "#ff8a3a", "#c86aff"), glow_col="#7af0ff"):
    out = mushroom(x, y, s, cols[0]) + mushroom(x + 52 * s, y + 10 * s, s * 0.62, cols[1]) + mushroom(x - 44 * s, y + 14 * s, s * 0.5, cols[2])
    if k.night:
        A(k, "lights", glow(k, x, y - 60 * s, 110 * s, glow_col, 0.42, flicker=False)
          + G(x, y, s, '<path d="M-50 -38 Q-46 -96 0 -98 Q46 -96 50 -38 Q0 -26 -50 -38z" fill="#9af8ff" opacity="0.45"/>'))
    return out


def log(x, y, s=1.0, snow=False, length=300):
    L = length
    inner = (f'<rect x="{-L / 2}" y="-70" width="{L}" height="70" rx="35" fill="#9a6438"/><rect x="{-L / 2}" y="-30" width="{L}" height="30" rx="15" fill="#7a4a28" opacity="0.6"/>'
             f'<path d="M{-L / 2 + 40} -50 h{L * 0.4:.0f} M{-L / 2 + 70} -24 h{L * 0.3:.0f}" stroke="#7a4a28" stroke-width="6" stroke-linecap="round"/>'
             f'<ellipse cx="{L / 2}" cy="-35" rx="26" ry="35" fill="#e8c08a"/><ellipse cx="{L / 2}" cy="-35" rx="16" ry="23" fill="none" stroke="#c89a62" stroke-width="5"/>'
             f'<ellipse cx="{L / 2}" cy="-35" rx="6" ry="9" fill="#c89a62"/>')
    if snow:
        inner += f'<path d="M{-L / 2 + 10} -64 Q0 -96 {L / 2 - 6} -66 Q{L / 4} -74 0 -70 Q{-L / 4} -66 {-L / 2 + 10} -64z" fill="#fff"/>'
    return G(x, y, s, inner)


def hollow_log(x, y, s=1.0, snow=False):
    inner = ('<path d="M-200 0 Q-210 -60 -190 -110 L180 -110 Q200 -60 190 0z" fill="#9a6438"/>'
             '<path d="M-200 0 Q-210 -30 -204 -50 L190 -50 Q196 -30 190 0z" fill="#7a4a28" opacity="0.55"/>'
             '<path d="M-150 -86 h120 M-60 -64 h140 M40 -88 h90" stroke="#7a4a28" stroke-width="7" stroke-linecap="round"/>'
             '<ellipse cx="180" cy="-55" rx="42" ry="56" fill="#e8c08a"/><ellipse cx="180" cy="-55" rx="30" ry="42" fill="#3a2010"/>'
             '<path d="M-120 -110 Q-110 -150 -86 -130 Q-80 -160 -60 -130 Q-60 -116 -70 -110z" fill="#6cbf4a"/>'
             '<path d="M-20 -108 q4 -26 12 -28 q2 18 -2 28z" fill="#7ad04a"/>')
    if snow:
        inner += '<path d="M-196 -100 Q-180 -136 -100 -128 Q20 -140 186 -112 L180 -104 Q0 -116 -196 -94z" fill="#fff"/>'
    return G(x, y, s, inner)


def stump(x, y, s=1.0, snow=False):
    inner = ('<path d="M-70 0 Q-96 6 -110 14 Q-76 -10 -64 -20 L-60 -110 L60 -110 L64 -20 Q80 -8 112 12 Q90 6 70 0z" fill="#9a6438"/>'
             '<path d="M20 -110 L60 -110 L64 -20 Q80 -8 112 12 Q90 6 70 0 L20 0z" fill="#7a4a28" opacity="0.6"/>'
             '<ellipse cx="0" cy="-110" rx="62" ry="20" fill="#e8c08a"/><ellipse cx="0" cy="-110" rx="40" ry="12" fill="none" stroke="#c89a62" stroke-width="4"/>'
             '<ellipse cx="0" cy="-110" rx="16" ry="5" fill="none" stroke="#c89a62" stroke-width="4"/>')
    if snow:
        inner += '<ellipse cx="0" cy="-116" rx="64" ry="20" fill="#fff"/>'
    return G(x, y, s, inner)


def fern(k, x, y, s=1.0, col="#3fa64a", flip=False):
    gid = k.id("fn")
    lt, dk = mix(col, "#ffffff", 0.22), mix(col, "#000000", 0.18)
    fr = ""
    for n_, (a, l) in enumerate(((-72, 150), (52, 150), (-44, 200), (24, 190), (-12, 220))):
        ca, sa = math.cos(math.radians(a - 90)), math.sin(math.radians(a - 90))
        ex, ey = ca * l, sa * l
        mx, my = ex * 0.5 - sa * 26, ey * 0.5 + ca * 26
        c1 = dk if n_ < 2 else (col if n_ < 4 else lt)
        lobes = ""
        for j in range(1, 10):
            f = j / 10
            px = 2 * (1 - f) * f * mx + f * f * ex
            py = 2 * (1 - f) * f * my + f * f * ey
            ll = 40 * (1 - f * 0.75)
            ang = math.degrees(math.atan2(ey, ex))
            for side in (-50, 50):
                lobes += f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{ll:.0f}" ry="{ll * 0.42:.0f}" fill="{c1}" transform="rotate({ang + side:.0f} {px:.0f} {py:.0f}) translate({ll * 0.75:.0f} 0)"/>'
        fr += lobes + f'<path d="M0 0 Q{mx:.0f} {my:.0f} {ex:.0f} {ey:.0f}" fill="none" stroke="{mix(c1, "#000000", 0.12)}" stroke-width="4" stroke-linecap="round"/>'
    swing(k, gid, 3, "0 0", 2.2 + k.rnd.uniform(0, 0.8))
    return G(x, y, s, fr, gid, flip)


def grass_clump(k, x, y, s=1.0, col="#4fae3c", n=9, h=100):
    gid = k.id("gc")
    bl = ""
    for i in range(n):
        dx = (i - n / 2) * 9
        tip = dx * 2.2 + k.rnd.uniform(-10, 10)
        hh = h * k.rnd.uniform(0.6, 1.0)
        c = col if i % 2 else (mix(col, "#ffffff", 0.2) if i % 3 else mix(col, "#000000", 0.12))
        bl += f'<path d="M{dx - 10:.0f} 0 Q{dx + tip * 0.3 - 4:.0f} {-hh * 0.6:.0f} {tip:.0f} {-hh:.0f} Q{dx + tip * 0.3 + 8:.0f} {-hh * 0.5:.0f} {dx + 10:.0f} 0z" fill="{c}"/>'
    swing(k, gid, 4, "0 0", 1.6 + k.rnd.uniform(0, 0.8))
    return G(x, y, s, bl, gid)


def reeds(k, x, y, s=1.0):
    gid = k.id("rd")
    inner = ""
    for dx, h in ((-30, 170), (-10, 220), (14, 190), (36, 150)):
        inner += (f'<path d="M{dx} 0 Q{dx + 4} {-h * 0.5} {dx + 8} {-h}" stroke="#4a9a3a" stroke-width="5" fill="none" stroke-linecap="round"/>'
                  f'<rect x="{dx + 1}" y="{-h - 6}" width="14" height="46" rx="7" fill="#8a5a34"/>')
    inner += ''.join(f'<path d="M{dx} 0 Q{dx + c} {-h * 0.6} {dx + c * 2.2} {-h}" stroke="#5fb63e" stroke-width="7" fill="none" stroke-linecap="round"/>'
                     for dx, c, h in ((-40, -20, 130), (-4, 14, 150), (30, 26, 120), (46, -10, 100)))
    swing(k, gid, 3, "0 0", 2.0 + k.rnd.uniform(0, 0.6))
    return G(x, y, s, inner, gid)


def path_dirt(k, top_x, top_y, top_w, bot_x, bot_w, col="#e6c48a", edge="#d0aa70"):
    snow = k.weather == "snow"
    if snow:
        col, edge = "#eef2fa", "#dfe6f2"
    l0, r0 = top_x - top_w / 2, top_x + top_w / 2
    l1, r1 = bot_x - bot_w / 2, bot_x + bot_w / 2
    d = (f"M{l0:.0f} {top_y} Q{l0 - 60:.0f} {top_y + 90} {(l0 + l1) / 2 - 40:.0f} {(top_y + 1080) / 2:.0f} Q{l1 + 40:.0f} {1000} {l1:.0f} 1090 "
         f"L{r1:.0f} 1090 Q{r1 + 40:.0f} 1000 {(r0 + r1) / 2 + 60:.0f} {(top_y + 1080) / 2:.0f} Q{r0 + 40:.0f} {top_y + 90} {r0:.0f} {top_y}z")
    out = f'<path d="{d}" fill="{edge}"/><path d="{d}" fill="{col}" transform="translate(0 6)"/>'
    if not snow:
        for i in range(9):
            f = (i + 0.5) / 9
            yy = top_y + (1080 - top_y) * f
            xx = (top_x * (1 - f) + bot_x * f) + k.rnd.uniform(-1, 1) * (top_w * (1 - f) + bot_w * f) * 0.3
            out += f'<ellipse cx="{xx:.0f}" cy="{yy:.0f}" rx="{6 + 10 * f:.0f}" ry="{3 + 5 * f:.0f}" fill="{edge}"/>'
    return out


def leaf_litter(k, n, y0, y1, cols, avoid=(560, 1360)):
    out = ""
    for i in range(n):
        x = k.rnd.uniform(0, 1920)
        y = k.rnd.uniform(y0, y1)
        sc = 0.6 + (y - y0) / max(1, y1 - y0) * 0.8
        out += (f'<path d="M0 0 Q8 -12 20 0 Q8 12 0 0z" fill="{cols[i % len(cols)]}" '
                f'transform="translate({x:.0f} {y:.0f}) rotate({k.rnd.uniform(0, 360):.0f}) scale({sc:.2f})"/>')
    return out


def falling(k, n, cols, kind="leaf", layer="front", xr=(0, 1920), speed=(6, 9), size=1.0):
    """leaves / petals drifting down across the frame, already mid-air when the shot starts"""
    if k.night:         # fewer and lighter at night, or the night tint turns them into dark flapping shapes
        n = max(3, int(n * 0.5))
        cols = [mix(c, "#ffffff", 0.4) for c in cols]
    for i in range(n):
        a, b, c = k.id("fa"), k.id("fb"), k.id("fc")
        x = k.rnd.uniform(*xr)
        col = cols[i % len(cols)]
        sc = size * k.rnd.uniform(0.7, 1.25)
        if kind == "leaf":
            shape = f'<path d="M-12 0 Q-2 -14 14 -2 Q4 12 -12 0z" fill="{col}"/><path d="M-12 0 L12 -1" stroke="{mix(col, "#000000", 0.25)}" stroke-width="2"/>'
        else:
            shape = f'<ellipse rx="9" ry="6" fill="{col}"/><ellipse cx="-2" cy="-1" rx="4" ry="2.5" fill="#fff" opacity="0.6"/>'
        A(k, layer, f'<g transform="translate({x:.0f} -50) scale({sc:.2f})"><g id="{a}"><g id="{b}"><g id="{c}">{shape}</g></g></g></g>')
        d = k.rnd.uniform(*speed)
        y0 = k.rnd.uniform(0, 1100)
        drift = k.rnd.uniform(40, 110) * (1 if i % 2 else -1)
        fd = k.rnd.uniform(1.2, 2.0)
        rot = k.rnd.choice((-1, 1)) * k.rnd.uniform(200, 420)
        ph = k.rnd.uniform(0, fd)

        def fn(st, t0, t1, a=a, b=b, c=c, d=d, y0=y0, drift=drift, fd=fd, rot=rot, ph=ph):
            first = d * (1180 - y0) / 1180
            st.tw(f"#{a}", {"y": y0}, t0, "set")
            st.tw(f"#{a}", {"y": 1180, "duration": first, "ease": "none"}, t0)
            st.tw(f"#{a}", {"y": 0}, t0 + first, "set")
            st.tw(f"#{a}", {"y": 1180, "duration": d, "ease": "none", "repeat": nrep(t0, t1, d)}, t0 + first)
            st.tw(f"#{b}", {"x": -drift}, t0, "set")
            st.tw(f"#{b}", {"x": drift, "duration": fd, "yoyo": True, "repeat": nrep(t0, t1, fd), "ease": "sine.inOut"}, t0 + ph)
            st.tw(f"#{c}", {"rotation": rot * (t1 - t0 + 1) / 4, "svgOrigin": "0 0", "duration": t1 - t0 + 1, "ease": "none"}, t0)
        k.anim(fn)


def sunbeams(k, x, n=4, ang=20):
    """soft light shafts from the top, breathing"""
    if not sunny(k):
        return
    col = {"morning": "#fff2c8", "sunset": "#ffd0a0"}.get(k.time, "#fffbe0")
    for i in range(n):
        bid = k.id("sb")
        x0 = x + i * 150 + k.rnd.uniform(-30, 30)
        w = k.rnd.uniform(50, 110)
        dx = math.tan(math.radians(ang)) * 900
        A(k, "props", f'<path id="{bid}" d="M{x0:.0f} -20 L{x0 + w:.0f} -20 L{x0 + w * 2.6 + dx:.0f} 900 L{x0 + dx:.0f} 900z" fill="{col}" opacity="0.22"/>')
        yoyo(k, f"#{bid}", {"opacity": 0.06}, 2.2 + i * 0.5, k.rnd.uniform(0, 1.5))


def smoke(k, x, y, s=1.0, col="#ffffff", n=4, period=3.0, layer="props"):
    ids = []
    out = ""
    for i in range(n):
        sid = k.id("sm")
        ids.append(sid)
        out += f'<circle id="{sid}" cx="{x:.0f}" cy="{y:.0f}" r="{14 * s:.0f}" fill="{col}" opacity="0"/>'
    A(k, layer, out)
    wind = 2.4 if k.weather == "windy" else 1

    def fn(st, t0, t1):
        for i, sid in enumerate(ids):
            st.tw(f"#{sid}", {"opacity": 0.75, "x": 0, "y": 0, "scale": 1}, t0, "set")
            st.tw(f"#{sid}", {"y": -180 * s, "x": 40 * s * wind, "scale": 2.6, "opacity": 0, "transformOrigin": "50% 50%", "duration": period,
                              "repeat": nrep(t0, t1, period), "ease": "power1.out"}, t0 + i * period / n - period * 0.5 + 0.5)
    k.anim(fn)


def water_lines(k, pts, col="#ffffff", op=0.6, w=4, speed=40, layer="ground"):
    """short shimmering lines at given points [(x, y, len)], gently sliding and fading"""
    out = ""
    for i, (x, y, l) in enumerate(pts):
        wid = k.id("wl")
        out += f'<path id="{wid}" d="M{x - l / 2:.0f} {y:.0f} q{l / 4:.0f} -5 {l / 2:.0f} 0 t{l / 2:.0f} 0" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" opacity="{op}"/>'
        d = 1.4 + (i % 4) * 0.35
        yoyo(k, f"#{wid}", {"x": speed * (1 if i % 2 else -1) * 0.5, "opacity": op * 0.15}, d, (i % 5) * 0.2)
    A(k, layer, out)


def splash_ring(x, y, rid, col="#ffffff"):
    return f'<ellipse id="{rid}" cx="{x:.0f}" cy="{y:.0f}" rx="10" ry="3" fill="none" stroke="{col}" stroke-width="4" opacity="0"/>'


def fish_jump(k, x, y, s=1.0, col="#ff8a3a", period=3.4, offset=0.6, layer="props", dir_=1):
    fid, r1, r2 = k.id("fj"), k.id("fr"), k.id("fr")
    fish = (f'<ellipse rx="30" ry="15" fill="{col}"/><path d="M-26 0 L-50 -16 L-46 0 L-50 16z" fill="{mix(col, "#ff4a4a", 0.4)}"/>'
            f'<path d="M-6 -14 Q4 -26 14 -13z" fill="{mix(col, "#ff4a4a", 0.4)}"/><circle cx="16" cy="-4" r="4" fill="#222"/><circle cx="17" cy="-5" r="1.5" fill="#fff"/>'
            f'<ellipse cx="2" cy="4" rx="14" ry="5" fill="#fff" opacity="0.35"/>')
    A(k, layer, splash_ring(x, y, r1) + splash_ring(x + 110 * s * dir_, y, r2)
      + f'<g transform="translate({x:.0f} {y:.0f}) scale({s * dir_:.2f} {s:.2f})"><g id="{fid}" opacity="0">{fish}</g></g>')

    def jump(st, t):
        st.tw(f"#{fid}", {"x": 0, "y": 0, "rotation": -50, "opacity": 1, "svgOrigin": "0 0"}, t, "set")
        st.tw(f"#{fid}", {"x": 55, "y": -120, "rotation": 0, "duration": 0.42, "ease": "power1.out", "svgOrigin": "0 0"}, t)
        st.tw(f"#{fid}", {"x": 110, "y": 0, "rotation": 55, "duration": 0.42, "ease": "power1.in", "svgOrigin": "0 0"}, t + 0.42)
        st.tw(f"#{fid}", {"opacity": 0}, t + 0.84, "set")
        for rid, tt in ((r1, t), (r2, t + 0.84)):
            st.tw(f"#{rid}", {"attr": {"rx": 10, "ry": 3}, "opacity": 0.9}, tt, "set")
            st.tw(f"#{rid}", {"attr": {"rx": 60, "ry": 14}, "opacity": 0, "duration": 0.8, "ease": "power1.out"}, tt)
    every(k, period, offset, jump)


# ============================================================================================ critters
def squirrel(k, x, y, s=1.0, flip=False):
    tid, bid = k.id("sqt"), k.id("sqb")
    c, dk, lt = "#c8743a", "#a85a2a", "#f4c890"
    inner = (f'<g id="{tid}"><path d="M-20 -20 Q-80 -10 -84 -80 Q-88 -150 -30 -150 Q-60 -120 -50 -90 Q-40 -50 -10 -40z" fill="{c}"/>'
             f'<path d="M-30 -150 Q-60 -120 -50 -90 Q-44 -64 -26 -52 Q-70 -70 -66 -110 Q-62 -140 -30 -150z" fill="{lt}" opacity="0.5"/></g>'
             f'<g id="{bid}"><ellipse cx="0" cy="-34" rx="30" ry="36" fill="{c}"/><ellipse cx="8" cy="-28" rx="16" ry="24" fill="{lt}"/>'
             f'<circle cx="16" cy="-78" r="24" fill="{c}"/><path d="M2 -96 L-2 -122 L16 -100z" fill="{dk}"/><circle cx="26" cy="-82" r="5" fill="#2a1a10"/>'
             f'<circle cx="28" cy="-84" r="1.8" fill="#fff"/><circle cx="40" cy="-72" r="4" fill="#3a2016"/><ellipse cx="22" cy="-68" rx="7" ry="4" fill="#ff9a8a" opacity="0.6"/>'
             f'<ellipse cx="24" cy="-40" rx="10" ry="12" fill="#8a5a2a"/><path d="M16 -50 Q24 -58 32 -50z" fill="#5a3a1a"/>'
             f'<ellipse cx="-12" cy="-2" rx="16" ry="6" fill="{dk}"/><ellipse cx="18" cy="-2" rx="12" ry="5" fill="{dk}"/></g>')
    swing(k, tid, 9, "-14 -30", 0.9)

    def nib(st, t):
        st.tw(f"#{bid}", {"y": -14, "duration": 0.16, "yoyo": True, "repeat": 3, "ease": "power1.out"}, t)
    every(k, 2.6, k.rnd.uniform(0.2, 1.2), nib)
    return G(x, y, s, inner, flip=flip)


def rabbit(k, x, y, s=1.0, hop=180, col="#f4f0ec"):
    rid, eid = k.id("rb"), k.id("re")
    dk = mix(col, "#8a7a8a", 0.35)
    inner = (f'<g id="{rid}"><ellipse cx="-30" cy="-16" rx="16" ry="14" fill="#fff"/><ellipse cx="0" cy="-36" rx="40" ry="32" fill="{col}"/>'
             f'<ellipse cx="-6" cy="-24" rx="24" ry="16" fill="{dk}" opacity="0.25"/><ellipse cx="16" cy="-4" rx="18" ry="7" fill="{dk}"/>'
             f'<g id="{eid}"><ellipse cx="26" cy="-112" rx="10" ry="34" fill="{col}" transform="rotate(-12 26 -112)"/>'
             f'<ellipse cx="27" cy="-110" rx="5" ry="24" fill="#ffb8c8" transform="rotate(-12 27 -110)"/>'
             f'<ellipse cx="44" cy="-108" rx="10" ry="32" fill="{col}" transform="rotate(14 44 -108)"/></g>'
             f'<circle cx="32" cy="-66" r="26" fill="{col}"/><circle cx="42" cy="-70" r="4.5" fill="#2a1a2a"/><circle cx="43" cy="-71" r="1.6" fill="#fff"/>'
             f'<ellipse cx="56" cy="-60" rx="4" ry="3" fill="#ff8aa8"/><ellipse cx="38" cy="-54" rx="7" ry="4" fill="#ffb0c0" opacity="0.6"/></g>')
    swing(k, eid, 6, "34 -82", 0.8)

    def hops(st, t0, t1):
        t, j, pos = t0 + 0.3, 0, 0
        while t < t1:
            nxt = pos + (hop / 3 if (j // 3) % 2 == 0 else -hop / 3)
            st.tw(f"#{rid}", {"x": (pos + nxt) / 2, "y": -40, "duration": 0.2, "ease": "power1.out"}, t)
            st.tw(f"#{rid}", {"x": nxt, "y": 0, "duration": 0.2, "ease": "power1.in"}, t + 0.2)
            if j % 3 == 2:
                st.tw(f"#{rid}", {"scaleX": -1 if (j // 3) % 2 == 0 else 1, "transformOrigin": "50% 50%", "duration": 0.01}, t + 0.6)
            pos = nxt
            t += 0.7 + (0.9 if j % 3 == 2 else 0)
            j += 1
    k.anim(hops)
    return G(x, y, s, inner)


def owl(k, x, y, s=1.0):
    lid = k.id("ol")
    eye = "#fff6a8" if k.night else "#ffffff"
    inner = (f'<ellipse cx="0" cy="-50" rx="44" ry="52" fill="#9a6a44"/><ellipse cx="0" cy="-34" rx="28" ry="32" fill="#e8c89a"/>'
             + "".join(f'<path d="M{dx - 6} {dy} q6 6 12 0" stroke="#b8946a" stroke-width="3" fill="none"/>' for dx, dy in ((-10, -40), (8, -40), (-1, -26), (-12, -16), (10, -16)))
             + f'<path d="M-40 -84 L-34 -112 L-16 -92z M40 -84 L34 -112 L16 -92z" fill="#7a4a2a"/>'
             f'<circle cx="-18" cy="-74" r="17" fill="{eye}"/><circle cx="18" cy="-74" r="17" fill="{eye}"/>'
             f'<circle cx="-16" cy="-72" r="8" fill="#2a1a10"/><circle cx="16" cy="-72" r="8" fill="#2a1a10"/><circle cx="-14" cy="-75" r="3" fill="#fff"/><circle cx="18" cy="-75" r="3" fill="#fff"/>'
             f'<g id="{lid}" opacity="0"><circle cx="-18" cy="-74" r="18" fill="#9a6a44"/><circle cx="18" cy="-74" r="18" fill="#9a6a44"/>'
             f'<path d="M-30 -72 q12 8 24 0 M6 -72 q12 8 24 0" stroke="#5a3a1a" stroke-width="3" fill="none"/></g>'
             f'<path d="M-6 -60 L6 -60 L0 -48z" fill="#ffa82a"/><path d="M-12 0 v-6 M12 0 v-6" stroke="#ffa82a" stroke-width="5" stroke-linecap="round"/>')
    hid = k.id("oh")

    def blink(st, t):
        st.tw(f"#{lid}", {"opacity": 1}, t, "set")
        st.tw(f"#{lid}", {"opacity": 0}, t + 0.18, "set")
    every(k, 2.8, k.rnd.uniform(0.3, 1.5), blink)
    swing(k, hid, 8, "0 -40", 1.8)
    if k.night:
        A(k, "lights", glow(k, x - 18 * s, y - 74 * s, 30 * s, "#fff6a8", 0.5) + glow(k, x + 18 * s, y - 74 * s, 30 * s, "#fff6a8", 0.5))
    return G(x, y, s, f'<g id="{hid}">{inner}</g>')


def deer(k, x, y, s=1.0):
    hid, tid = k.id("dh"), k.id("dt")
    c, lt, dk = "#c8844a", "#f2d2a8", "#9a6236"
    inner = (f'<path d="M-60 -60 L-66 0 M-40 -56 L-42 0 M40 -56 L44 0 M58 -60 L62 0" stroke="{dk}" stroke-width="11" stroke-linecap="round"/>'
             f'<g id="{tid}"><ellipse cx="-80" cy="-96" rx="12" ry="18" fill="{lt}"/></g>'
             f'<ellipse cx="0" cy="-90" rx="84" ry="44" fill="{c}"/><ellipse cx="0" cy="-74" rx="60" ry="20" fill="{lt}" opacity="0.6"/>'
             + "".join(f'<circle cx="{dx}" cy="{dy}" r="6" fill="#fff" opacity="0.8"/>' for dx, dy in ((-30, -110), (-6, -116), (20, -108), (-16, -96), (8, -98)))
             + f'<g id="{hid}"><path d="M50 -110 Q70 -150 80 -170 L104 -160 Q90 -130 76 -100z" fill="{c}"/>'
             f'<ellipse cx="98" cy="-176" rx="32" ry="24" fill="{c}"/><ellipse cx="122" cy="-166" rx="14" ry="11" fill="{lt}"/><circle cx="132" cy="-170" r="5" fill="#2a1a10"/>'
             f'<circle cx="100" cy="-184" r="5" fill="#2a1a10"/><circle cx="101" cy="-186" r="1.6" fill="#fff"/>'
             f'<ellipse cx="74" cy="-200" rx="16" ry="8" fill="{c}" transform="rotate(-30 74 -200)"/>'
             f'<path d="M86 -196 Q80 -230 66 -240 M80 -222 L64 -222 M100 -198 Q110 -232 124 -238 M108 -222 L124 -220" stroke="#8a5a34" stroke-width="6" fill="none" stroke-linecap="round"/></g>')

    def graze(st, t):
        st.tw(f"#{hid}", {"rotation": 62, "svgOrigin": "60 -100", "duration": 0.7, "ease": "power1.inOut"}, t)
        st.tw(f"#{hid}", {"rotation": 54, "svgOrigin": "60 -100", "duration": 0.25, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, t + 0.7)
        st.tw(f"#{hid}", {"rotation": 0, "svgOrigin": "60 -100", "duration": 0.7, "ease": "power1.inOut"}, t + 1.8)
    every(k, 4.2, k.rnd.uniform(0.2, 1.0), graze)
    swing(k, tid, 14, "-76 -104", 0.5)
    return G(x, y, s, inner)


def hedgehog(k, x, y, s=1.0, walk=160):
    hid = k.id("hh")
    sp = "".join(f'<path d="M{-60 + i * 12} {-30 - 26 * math.sin(i / 10 * math.pi):.0f} l6 -22 l6 22z" fill="#7a5034"/>' for i in range(11))
    inner = (f'<g id="{hid}">{sp}<path d="M-64 0 Q-70 -70 0 -66 Q50 -64 58 -20 Q60 0 40 0z" fill="#9a6a44"/>'
             f'<path d="M-50 -40 q10 -10 20 0 M-20 -52 q10 -10 20 0 M10 -48 q10 -10 20 0 M-36 -20 q10 -10 20 0" stroke="#6a4226" stroke-width="4" fill="none"/>'
             f'<path d="M30 -40 Q60 -40 84 -14 Q70 0 30 0z" fill="#f2d2a8"/><circle cx="86" cy="-14" r="7" fill="#2a1a10"/><circle cx="56" cy="-24" r="5" fill="#2a1a10"/>'
             f'<circle cx="57" cy="-25" r="1.6" fill="#fff"/><ellipse cx="54" cy="-12" rx="7" ry="4" fill="#ffaa9a" opacity="0.7"/>'
             f'<ellipse cx="-30" cy="0" rx="12" ry="5" fill="#6a4226"/><ellipse cx="30" cy="0" rx="12" ry="5" fill="#6a4226"/></g>')

    def go(st, t0, t1):
        d = 5.0
        st.tw(f"#{hid}", {"x": walk, "duration": d, "yoyo": True, "repeat": nrep(t0, t1, d), "ease": "sine.inOut"}, t0)
        st.tw(f"#{hid}", {"y": -5, "duration": 0.22, "yoyo": True, "repeat": nrep(t0, t1, 0.22), "ease": "sine.inOut"}, t0)
    k.anim(go)
    return G(x, y, s, inner)


def bird_perch(k, x, y, s=1.0, col="#4aa8ff", belly="#ffe0a0"):
    bid = k.id("bp")
    inner = (f'<path d="M-30 -10 L-56 4 L-50 -14z" fill="{mix(col, "#000000", 0.2)}"/><ellipse cx="0" cy="-22" rx="30" ry="22" fill="{col}"/>'
             f'<ellipse cx="6" cy="-14" rx="18" ry="12" fill="{belly}"/><circle cx="22" cy="-42" r="16" fill="{col}"/><path d="M36 -44 l14 4 l-14 4z" fill="#ffa82a"/>'
             f'<circle cx="26" cy="-46" r="3.5" fill="#222"/><path d="M-12 -30 Q0 -40 12 -26" fill="{mix(col, "#000000", 0.15)}"/>'
             f'<path d="M-4 0 v-4 M8 0 v-4" stroke="#ffa82a" stroke-width="3"/>')

    def hop(st, t):
        st.tw(f"#{bid}", {"y": -16, "duration": 0.14, "yoyo": True, "repeat": 1, "ease": "power1.out"}, t)
        st.tw(f"#{bid}", {"rotation": 18, "svgOrigin": "0 0", "duration": 0.2, "yoyo": True, "repeat": 1}, t + 0.6)
    every(k, 2.3, k.rnd.uniform(0.2, 1.2), hop)
    return G(x, y, s, inner, bid)


def bees(k, cx, cy, n=3, rx=120, ry=60, layer="props"):
    if k.night or wet(k):
        return
    for i in range(n):
        a, b, w = k.id("be"), k.id("be"), k.id("bw")
        bee = (f'<g id="{w}"><ellipse cx="-4" cy="-12" rx="9" ry="12" fill="#ffffff" opacity="0.8"/><ellipse cx="8" cy="-12" rx="8" ry="11" fill="#ffffff" opacity="0.8"/></g>'
               f'<ellipse rx="15" ry="11" fill="#ffd23a"/><path d="M-4 -10 v20 M5 -10 v20" stroke="#3a2a2a" stroke-width="5"/><circle cx="14" cy="-2" r="7" fill="#3a2a2a"/>'
               f'<circle cx="16" cy="-4" r="2" fill="#fff"/>')
        A(k, layer, f'<g transform="translate({cx + k.rnd.uniform(-30, 30):.0f} {cy + k.rnd.uniform(-20, 20):.0f}) scale(0.9)"><g id="{a}"><g id="{b}">{bee}</g></g></g>')
        yoyo(k, f"#{a}", {"x": rx * (1 if i % 2 else -1)}, 1.7 + i * 0.37, 0, start={"x": -rx * 0.5 * (1 if i % 2 else -1)})
        yoyo(k, f"#{b}", {"y": ry * (1 if i % 2 else -1)}, 0.9 + i * 0.23, 0.1 * i, start={"y": -ry * 0.4})
        yoyo(k, f"#{w}", {"scaleY": 0.3, "transformOrigin": "50% 100%"}, 0.06)


def dragonflies(k, pts, layer="props"):
    if k.night or wet(k):
        return
    for i, (x, y) in enumerate(pts):
        a, b, w = k.id("df"), k.id("df"), k.id("dw")
        col = ("#3ac8ff", "#7a6aff", "#3ae0a0")[i % 3]
        body = (f'<g id="{w}"><ellipse cx="-6" cy="-12" rx="7" ry="22" fill="#e8f8ff" opacity="0.75" transform="rotate(-60 -6 -12)"/>'
                f'<ellipse cx="6" cy="-12" rx="7" ry="22" fill="#e8f8ff" opacity="0.75" transform="rotate(60 6 -12)"/></g>'
                f'<rect x="-40" y="-4" width="56" height="8" rx="4" fill="{col}"/><circle cx="22" cy="0" r="9" fill="{col}"/><circle cx="26" cy="-3" r="3" fill="#222"/>')
        A(k, layer, f'<g transform="translate({x} {y})"><g id="{a}"><g id="{b}">{body}</g></g></g>')
        yoyo(k, f"#{a}", {"x": 160 * (1 if i % 2 else -1)}, 2.1 + i * 0.4, 0, ease="power2.inOut")
        yoyo(k, f"#{b}", {"y": -50}, 0.7 + i * 0.2, 0.1, ease="sine.inOut")
        yoyo(k, f"#{w}", {"scaleX": 0.4, "transformOrigin": "50% 50%"}, 0.05)


def flock(k, n=5, y=220, col="#4a4a5a", period=14, delay=1.0, size=1.0):
    """a V of birds (geese) crossing the sky"""
    if k.night:
        return
    fid = k.id("fk")
    birds = ""
    wings = []
    for i in range(n):
        dx, dy = -abs(i - n // 2) * 50, abs(i - n // 2) * 30 + (i - n // 2) * 0
        wid = k.id("fw")
        wings.append(wid)
        birds += (f'<g transform="translate({dx} {dy + (i - n // 2) * 4})"><ellipse rx="16" ry="8" fill="{col}"/><circle cx="16" cy="-6" r="6" fill="{col}"/>'
                  f'<g id="{wid}"><path d="M-10 -2 Q0 -30 10 -2z" fill="{mix(col, "#ffffff", 0.2)}"/></g></g>')
    k.add("sky", f'<g transform="translate(-200 {y}) scale({size})"><g id="{fid}">{birds}</g></g>')

    def fly(st, t0, t1):
        t = t0 + delay
        while t < t1:
            st.tw(f"#{fid}", {"x": 0, "y": 0}, t, "set")
            st.tw(f"#{fid}", {"x": 2400 / size, "y": -60, "duration": period, "ease": "none"}, t)
            t += period + 3
        for i, w in enumerate(wings):
            st.tw(f"#{w}", {"scaleY": -1, "svgOrigin": "0 -2", "duration": 0.3, "yoyo": True, "repeat": nrep(t0, t1, 0.3), "ease": "sine.inOut"}, t0 + i * 0.07)
    k.anim(fly)


# ============================================================================================ FOREST
@bgkit.theme("forest", weathers=("clear", "cloudy", "windy", "rain", "snow"), arrangements=2)
def forest(k):
    snow = k.weather == "snow"
    k.sky()
    A(k, "far", f'<path d="{wave_path(690, 30, 5, phase=1.3)}" fill="{"#e2ecf6" if snow else "#a8d8a0"}"/>')
    A(k, "far", far_pines(k, 760, ("#cfe0f0", "#b8cce2") if snow else ("#7cc493", "#5fae7e"), 2, (110, 190)))
    k.ground(845, ("#8ed25e", "#5aa83c"), flowers=False, wave=12)
    A(k, "ground", path_dirt(k, 980 if k.arr == 0 else 820, 850, 70, 900 if k.arr == 0 else 1060, 520))
    if k.arr == 0:
        # left: the big hollow oak with an owl; right: a stand of pines, a stump with a squirrel
        A(k, "mid", pine(k, 420, 860, 0.75, ("#3aa060", "#58c07c", "#2a8048")))
        A(k, "mid", pine(k, 1520, 860, 0.85) + pine(k, 1890, 870, 1.15))
        A(k, "props", big_oak(k, 170, 1000, 1.0, hole=True))
        A(k, "props", owl(k, 170, 1000 - 400, 0.8))
        A(k, "props", pine(k, 1700, 960, 1.3, ("#2a9055", "#46b06c", "#1d6a40")))
        A(k, "props", stump(1470, 960, 0.8, snow))
        A(k, "props", squirrel(k, 1470, 960 - 86, 0.8))
        if not snow:
            A(k, "props", shrooms(k, 470, 1010, 0.8) + fern(k, 330, 1060, 0.9) + fern(k, 1560, 1040, 0.8, flip=True))
            A(k, "props", rabbit(k, 250, 1050, 0.9, hop=200))
        else:
            A(k, "props", rabbit(k, 250, 1050, 0.9, hop=200, col="#c9a27e"))   # a brown hare shows up on the snow
        sunbeams(k, 420, 4, 18)
    else:
        # right: oak with a long branch (bird + nest); left: fallen hollow log, hedgehog, grazing deer behind
        A(k, "mid", pine(k, 120, 880, 1.15) + pine(k, 330, 850, 0.75, ("#3aa060", "#58c07c", "#2a8048")))
        A(k, "mid", deer(k, 470, 845, 0.6))
        A(k, "mid", pine(k, 1490, 850, 0.6, ("#3aa060", "#58c07c", "#2a8048")))
        A(k, "props", big_oak(k, 1760, 1000, 1.0, hole=False, branch=-1))
        A(k, "props", bird_perch(k, 1760 - 380, 1000 - 668, 0.9, "#ff6a5a", "#ffe0a0"))
        A(k, "props", hollow_log(260, 1010, 1.0, snow))
        A(k, "props", hedgehog(k, 40, 1060, 0.8, walk=330) if not snow else "")
        if not snow:
            A(k, "props", shrooms(k, 470, 1000, 0.75, ("#ff8a3a", "#ff4a4a", "#ffd23a")) + fern(k, 1500, 1050, 0.9) + grass_clump(k, 1620, 1050, 1.0))
        sunbeams(k, 1100, 4, -18)
    if k.arr == 0:
        A(k, "front", k.bush(1880, 1120, 1.2))
    if not snow:
        falling(k, 7, ("#7ad04a", "#5fb63e", "#a8e060"), speed=(7, 11))
    k.butterflies(2)
    if k.night:
        k.fireflies(18)


# ============================================================================================ AUTUMN WOODS
AUT = (("#ff9a3a", "#e8642a", "#ffc23a"), ("#e8463a", "#c8302a", "#ff7a5a"), ("#ffc23a", "#f0a020", "#ffe070"), ("#ff7a2a", "#d8541e", "#ffa84a"))


def birch(k, x, y, s=1.0, cols=("#ffd23a", "#f0b020", "#ffe680")):
    gid = k.id("bi")
    snow = k.weather == "snow"
    if snow:
        cols = ("#eef4fc", "#d8e2f0", "#ffffff")
    marks = "".join(f'<path d="M{-10 if i % 2 else 2} {-40 - i * 52} h{12 if i % 2 else 10}" stroke="#3a3a44" stroke-width="5" stroke-linecap="round"/>' for i in range(7))
    crown = "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{c}"/>' for cx, cy, rx, ry, c in
                    ((0, -380, 90, 130, cols[0]), (-50, -320, 60, 80, cols[1]), (52, -330, 58, 84, cols[1]), (-14, -440, 54, 70, cols[2]), (24, -360, 30, 50, cols[2])))
    swing(k, gid, 1.6, "0 -260", 2.4 + k.rnd.uniform(0, 0.6))
    return G(x, y, s, f'<path d="M-14 0 L-10 -380 L10 -380 L14 0z" fill="#f6f2ea"/><path d="M4 0 L4 -380 L10 -380 L14 0z" fill="#d8d0c4"/>{marks}<g id="{gid}">{crown}</g>')


def leaf_pile(k, x, y, s=1.0, cols=("#ff9a3a", "#e8642a", "#ffc23a", "#c8302a")):
    pid = k.id("lp")
    mound = f'<path d="M-130 0 Q-120 -70 -40 -86 Q30 -100 90 -70 Q140 -40 134 0z" fill="{cols[0]}"/><path d="M20 -94 Q100 -76 134 0 L40 0 Q70 -50 20 -94z" fill="{cols[1]}" opacity="0.6"/>'
    for i in range(26):
        a = k.rnd.uniform(0, math.pi)
        r = k.rnd.uniform(0.2, 1.0)
        lx, ly = math.cos(a) * 120 * r, -math.sin(a) * 80 * r - 8
        mound += f'<path d="M-12 0 Q-2 -12 14 -2 Q4 10 -12 0z" fill="{cols[i % len(cols)]}" transform="translate({lx:.0f} {ly:.0f}) rotate({k.rnd.uniform(0, 360):.0f})"/>'
    tossed = []
    for i in range(3):
        tid = k.id("lt")
        tossed.append(tid)
        mound += f'<g id="{tid}" opacity="0"><path d="M-12 0 Q-2 -12 14 -2 Q4 10 -12 0z" fill="{cols[(i + 1) % len(cols)]}"/></g>'

    def rustle(st, t):
        st.tw(f"#{pid}", {"scaleY": 1.08, "scaleX": 0.97, "svgOrigin": "0 0", "duration": 0.12, "yoyo": True, "repeat": 3}, t)
        for i, tid in enumerate(tossed):
            dx = (i - 1) * 70
            st.tw(f"#{tid}", {"x": 0, "y": -60, "rotation": 0, "opacity": 1}, t, "set")
            st.tw(f"#{tid}", {"x": dx, "y": -170 - i * 20, "rotation": 200, "svgOrigin": "0 0", "duration": 0.6, "ease": "power2.out"}, t)
            st.tw(f"#{tid}", {"x": dx * 1.6, "y": -20, "rotation": 400, "svgOrigin": "0 0", "duration": 1.2, "ease": "sine.in"}, t + 0.6)
            st.tw(f"#{tid}", {"opacity": 0}, t + 1.8, "set")
    every(k, 3.6, k.rnd.uniform(0.3, 1.2), rustle)
    return G(x, y, s, mound, pid)


def swing_tree(k, x, y, s=1.0, cols=AUT[0]):
    """tree with a long low branch and a tyre swing"""
    snow = k.weather == "snow"
    c, dk, lt = cols if not snow else ("#eef4fc", "#d8e2f0", "#ffffff")
    gid, sw = k.id("st"), k.id("sw")
    trunk = ('<path d="M-60 0 Q-100 4 -130 16 Q-70 -6 -50 -30 Q-40 -260 -54 -520 L54 -520 Q40 -260 52 -30 Q74 -6 132 14 Q100 4 60 0z" fill="#8a5a34"/>'
             '<path d="M20 -520 L54 -520 Q40 -260 52 -30 Q74 -6 132 14 Q100 4 60 0 L22 -6 Q36 -260 20 -520z" fill="#6e4426" opacity="0.8"/>'
             '<path d="M30 -420 Q160 -440 300 -500 L306 -474 Q170 -404 40 -370z" fill="#8a5a34"/>')
    crown = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{cc}"/>' for cx, cy, r, cc in
                    ((-130, -560, 150, dk), (140, -580, 160, dk), (0, -650, 190, c), (-200, -640, 120, c), (230, -650, 130, c), (320, -540, 90, dk), (300, -580, 70, c),
                     (-60, -720, 110, lt), (120, -700, 80, lt), (-150, -560, 60, lt)))
    tyre = (f'<g id="{sw}"><path d="M0 0 L0 270" stroke="#c8a070" stroke-width="6"/><ellipse cx="0" cy="300" rx="48" ry="34" fill="#3a3a44"/>'
            f'<ellipse cx="0" cy="300" rx="24" ry="14" fill="#7a5034"/><path d="M-36 286 Q0 268 36 286" stroke="#5a5a66" stroke-width="5" fill="none"/></g>')
    swing(k, gid, 0.9, "0 -500", 3.0)
    k.anim(lambda st, t0, t1: st.tw(f"#{sw}", {"rotation": -12, "svgOrigin": "0 0"}, t0, "set"))
    k.anim(lambda st, t0, t1: st.tw(f"#{sw}", {"rotation": 12, "svgOrigin": "0 0", "duration": 1.5, "yoyo": True, "repeat": nrep(t0, t1, 1.5), "ease": "sine.inOut"}, t0))
    return G(x, y, s, trunk + f'<g transform="translate(250 -470)">{tyre}</g><g id="{gid}">{crown}</g>')


def rail_fence(y, x0=-20, x1=1940, col="#a8764a", step=240, snow=False):
    dk = mix(col, "#000000", 0.2)
    out = ""
    x = x0
    while x < x1:
        out += f'<rect x="{x - 10}" y="{y - 120}" width="22" height="130" rx="6" fill="{col}"/><rect x="{x + 4}" y="{y - 120}" width="8" height="130" fill="{dk}" opacity="0.6"/>'
        if snow:
            out += f'<ellipse cx="{x + 1}" cy="{y - 122}" rx="14" ry="7" fill="#fff"/>'
        x += step
    out += (f'<path d="M{x0} {y - 92} L{x1} {y - 86}" stroke="{col}" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M{x0} {y - 46} L{x1} {y - 52}" stroke="{col}" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M{x0} {y - 87} L{x1} {y - 81}" stroke="{dk}" stroke-width="4" opacity="0.5"/><path d="M{x0} {y - 41} L{x1} {y - 47}" stroke="{dk}" stroke-width="4" opacity="0.5"/>')
    if snow:
        out += f'<path d="M{x0} {y - 100} L{x1} {y - 94}" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
    return out


def lantern(k, x, y, s=1.0, col="#ffcf5a", hang=False):
    """jar / camping lantern; glows at night (and gently at sunset)"""
    on = k.night or k.time == "sunset"
    inner = ((f'<path d="M0 -60 L0 -34" stroke="#4a4a5a" stroke-width="4"/>' if hang else "")
             + f'<path d="M-16 -34 Q0 -48 16 -34z" fill="#4a4a5a"/><rect x="-16" y="-34" width="32" height="40" rx="8" fill="{col if on else "#e8f4ff"}" opacity="{1 if on else 0.8}"/>'
             f'<rect x="-16" y="-34" width="32" height="40" rx="8" fill="none" stroke="#4a4a5a" stroke-width="4"/><rect x="-18" y="4" width="36" height="8" rx="4" fill="#4a4a5a"/>'
             + (f'<ellipse cx="0" cy="-12" rx="6" ry="10" fill="#fff6c0"/>' if on else ""))
    if on:
        A(k, "lights", glow(k, x, y - 14 * s, 140 * s, col, 0.5 if k.night else 0.3, flicker=True)
          + G(x, y, s, f'<rect x="-16" y="-34" width="32" height="40" rx="8" fill="{col}" opacity="0.8"/><ellipse cx="0" cy="-12" rx="6" ry="10" fill="#fff6c0"/>'))
    return G(x, y, s, inner)


def lantern_post(k, x, y, s=1.0):
    post = (f'<rect x="-9" y="-250" width="18" height="250" rx="6" fill="#8a5a34"/><rect x="2" y="-250" width="7" height="250" fill="#6e4426"/>'
            f'<path d="M0 -240 L50 -240" stroke="#6e4426" stroke-width="10" stroke-linecap="round"/>')
    return G(x, y, s, post) + lantern(k, x + 46 * s, y - 180 * s, s, hang=True)


def pumpkin(x, y, s=1.0, col="#ff8a1a", face=False, lit=False):
    dk, lt = mix(col, "#a03a00", 0.35), mix(col, "#ffffff", 0.25)
    inner = (f'<path d="M-6 -86 Q-4 -110 10 -116" stroke="#5a8a2a" stroke-width="10" fill="none" stroke-linecap="round"/>'
             f'<ellipse cx="-44" cy="-44" rx="40" ry="44" fill="{dk}"/><ellipse cx="44" cy="-44" rx="40" ry="44" fill="{dk}"/>'
             f'<ellipse cx="-22" cy="-46" rx="38" ry="48" fill="{col}"/><ellipse cx="22" cy="-46" rx="38" ry="48" fill="{col}"/>'
             f'<ellipse cx="0" cy="-46" rx="30" ry="50" fill="{lt}"/><ellipse cx="-30" cy="-64" rx="10" ry="18" fill="#fff" opacity="0.3"/>')
    if face:
        fc = "#ffe27a" if lit else "#7a3a0a"
        inner += (f'<path d="M-36 -60 L-20 -80 L-6 -60z M6 -60 L20 -80 L36 -60z" fill="{fc}"/>'
                  f'<path d="M-40 -34 Q0 0 40 -34 Q30 -30 22 -24 L16 -34 L6 -22 L-6 -22 L-16 -34 L-22 -24 Q-30 -30 -40 -34z" fill="{fc}"/>')
    return G(x, y, s, inner)


def wheelbarrow(k, x, y, s=1.0, load="leaves", cols=AUT[0]):
    stuff = ""
    if load == "leaves":
        stuff = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{cc}"/>' for cx, cy, r, cc in
                        ((-60, -120, 40, cols[0]), (-10, -136, 46, cols[1]), (50, -124, 40, cols[2]), (90, -110, 30, cols[0])))
    elif load == "apples":
        stuff = "".join(f'<circle cx="{-70 + i * 30 + (j % 2) * 15}" cy="{-112 - j * 22}" r="17" fill="{"#ff4a4a" if (i + j) % 3 else "#ffd23a"}"/>' for j in range(2) for i in range(6 - j))
    elif load == "pumpkins":
        stuff = pumpkin(-50, -100, 0.55) + pumpkin(30, -100, 0.7) + pumpkin(-10, -140, 0.45)
    inner = (f'<path d="M80 -40 L200 -10" stroke="#8a5a34" stroke-width="10" stroke-linecap="round"/>{stuff}'
             f'<path d="M-110 -110 L120 -110 L90 -40 L-80 -40z" fill="#3aa0e8"/><path d="M-110 -110 L120 -110 L114 -94 L-104 -94z" fill="#7ac8ff"/>'
             f'<path d="M-40 -40 L-50 0 M60 -40 L64 0" stroke="#5a5a6a" stroke-width="8" stroke-linecap="round"/>'
             f'<circle cx="-100" cy="-26" r="26" fill="#3a3a44"/><circle cx="-100" cy="-26" r="10" fill="#bababa"/>')
    return G(x, y, s, inner)


@bgkit.theme("autumn_woods", weathers=("clear", "cloudy", "windy", "rain"), arrangements=2)
def autumn_woods(k):
    k.sky()
    haze = "#ffe8c8" if k.time != "night" else "#8a90c0"
    A(k, "far", f'<path d="{wave_path(700, 34, 5, phase=2.1)}" fill="{mix("#e8b868", haze, 0.3)}"/>')
    A(k, "far", far_blobs(k, 790, [mix(c, haze, 0.35) for c in ("#f0a050", "#e87a40", "#f4c050", "#d8603a", "#c8b050")], (45, 80)))
    k.ground(850, ("#d6c46a", "#a99a48"), flowers=False, wave=12)
    A(k, "ground", path_dirt(k, 900 if k.arr == 0 else 1000, 852, 80, 960, 560, "#dcae74", "#c4905a"))
    A(k, "ground", leaf_litter(k, 90, 860, 1075, ("#ff9a3a", "#e8642a", "#ffc23a", "#c8302a", "#d88a2a")))
    if k.arr == 0:
        A(k, "mid", k.tree(1900, 870, 0.9, "autumn", AUT[3]) + birch(k, 1540, 860, 0.75))
        A(k, "props", k.tree(230, 960, 1.3, "autumn", AUT[0]) + birch(k, 470, 930, 0.85, AUT[2]))
        A(k, "props", k.tree(1700, 980, 1.25, "autumn", AUT[1]))
        A(k, "props", stump(390, 1030, 0.7) + squirrel(k, 390, 1030 - 76, 0.7))
        A(k, "props", mushroom(310, 1050, 0.6, "#c8642a", "#ffe0b0"))
        A(k, "props", lantern_post(k, 1440, 940, 0.9))
        A(k, "props", leaf_pile(k, 1560, 1010, 0.9))
        A(k, "props", leaf_pile(k, 120, 1070, 0.8, AUT[1] + ("#ffc23a",)))
    else:
        A(k, "mid", rail_fence(870))
        A(k, "mid", birch(k, 1530, 880, 0.9) + k.tree(1350, 850, 0.45, "autumn", AUT[2]))
        A(k, "props", swing_tree(k, 190, 980, 1.05, AUT[0]))
        A(k, "props", k.tree(1820, 990, 1.25, "autumn", AUT[1]))
        A(k, "props", wheelbarrow(k, 1600, 1010, 0.9))
        A(k, "props", pumpkin(1480, 1030, 0.6) + pumpkin(1430, 1050, 0.45, "#ffa82a"))
        A(k, "props", leaf_pile(k, 560, 900, 0.5, AUT[2] + ("#e8642a",)))
        A(k, "props", hedgehog(k, 1720, 1070, 0.75, walk=-260))
        A(k, "props", lantern(k, 470, 760, 0.9) + lantern(k, 1430, 761, 0.9))
    flock(k, 5, 230 if k.arr == 0 else 300, "#5a5a6a", 15, 0.5, 0.9)
    falling(k, 16 if k.weather != "windy" else 10, ("#ff9a3a", "#e8642a", "#ffc23a", "#c8302a"), speed=(6, 10))
    if k.night:
        k.fireflies(12)


# ============================================================================================ JUNGLE
JG = ("#2f9a4a", "#45b25a", "#227a3a")


def big_leaf(k, x, y, s=1.0, rot=0, col="#2f9a3a", kind="banana", sway=True):
    gid = k.id("bl")
    lt, dk = mix(col, "#ffffff", 0.18), mix(col, "#000000", 0.25)
    if kind == "banana":
        inner = (f'<path d="M0 0 Q80 -90 300 -60 Q200 40 0 0z" fill="{col}"/><path d="M0 0 Q150 -30 300 -60 Q200 40 0 0z" fill="{dk}" opacity="0.35"/>'
                 f'<path d="M0 0 Q150 -30 300 -60" stroke="{lt}" stroke-width="6" fill="none"/>'
                 + "".join(f'<path d="M{40 + i * 40} {-10 - i * 7} q20 -30 40 -46" stroke="{lt}" stroke-width="3" fill="none" opacity="0.7"/>' for i in range(6)))
    else:   # monstera-ish heart leaf
        inner = (f'<path d="M0 0 Q20 -120 140 -150 Q260 -150 290 -40 Q280 60 150 80 Q40 80 0 0z" fill="{col}"/>'
                 f'<path d="M0 0 Q140 -30 280 -40" stroke="{lt}" stroke-width="7" fill="none"/>'
                 + "".join(f'<path d="M{60 + i * 50} {-10 - i * 6} Q{90 + i * 50} {-70} {100 + i * 50} {-130 + i * 10}" stroke="{lt}" stroke-width="3.5" fill="none" opacity="0.7"/>' for i in range(4))
                 + "".join(f'<path d="M{80 + i * 55} {70 - i * 8} l14 -40 l14 0 l-8 42z" fill="{mix(col, "#000000", 0.35)}" opacity="0.5"/>' for i in range(3)))
    if sway:
        swing(k, gid, 3.5, "0 0", 2.0 + k.rnd.uniform(0, 1.0))
    return f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot}) scale({s:.2f})"><g id="{gid}">{inner}</g></g>'


def vine(k, x, length, col="#3f8a32", leaf="#4fae3c", y0=-10):
    gid = k.id("vn")
    pts = ""
    for j in range(int(length / 70)):
        yy = 50 + j * 70
        side = -1 if j % 2 else 1
        pts += (f'<ellipse cx="{side * 20}" cy="{yy}" rx="22" ry="11" fill="{leaf}" transform="rotate({side * 30} {side * 20} {yy})"/>')
    inner = f'<path d="M0 0 Q26 {length * 0.35:.0f} -6 {length * 0.7:.0f} Q-20 {length * 0.85:.0f} 4 {length}" stroke="{col}" stroke-width="9" fill="none" stroke-linecap="round"/>{pts}'
    swing(k, gid, 3, "0 0", 2.4 + k.rnd.uniform(0, 1.0))
    return G(x, y0, 1.0, inner, gid)


def hibiscus_bush(k, x, y, s=1.0, cols=("#ff3b6a", "#ff8a1a", "#ff5ac8")):
    gid = k.id("hb")
    inner = (f'<circle cx="-70" cy="-60" r="80" fill="#2f8a3a"/><circle cx="60" cy="-70" r="86" fill="#3a9a40"/><circle cx="0" cy="-110" r="80" fill="#45b04c"/>'
             f'<rect x="-150" y="-60" width="290" height="60" rx="30" fill="#2f8a3a"/>')
    for i, (fx, fy) in enumerate(((-90, -90), (30, -140), (90, -70), (-20, -50))):
        c = cols[i % len(cols)]
        petals = "".join(f'<ellipse cx="{fx + 20 * math.cos(a):.0f}" cy="{fy + 20 * math.sin(a):.0f}" rx="20" ry="15" fill="{c}" '
                         f'transform="rotate({math.degrees(a):.0f} {fx + 20 * math.cos(a):.0f} {fy + 20 * math.sin(a):.0f})"/>' for a in (0, 1.26, 2.51, 3.77, 5.03))
        inner += petals + f'<circle cx="{fx}" cy="{fy}" r="8" fill="#ffd23a"/><path d="M{fx} {fy} l16 -16" stroke="#ffd23a" stroke-width="3"/>'
    swing(k, gid, 1.5, "0 0", 2.4)
    if k.night:
        A(k, "lights", "".join(glow(k, x + fx * s, y + fy * s, 40 * s, "#ff9ad8", 0.35) for fx, fy in ((-90, -90), (30, -140))))
    return G(x, y, s, inner, gid)


def monkey(k, x, y, s=1.0):
    """hangs by one arm from (x, y) and swings"""
    mid = k.id("mk")
    c, lt = "#8a5a34", "#f2cfa0"
    inner = (f'<path d="M0 0 Q6 40 0 80" stroke="{c}" stroke-width="16" fill="none" stroke-linecap="round"/><circle cx="0" cy="0" r="12" fill="{lt}"/>'
             f'<path d="M10 200 Q70 220 70 170 Q70 140 50 150" stroke="{c}" stroke-width="10" fill="none" stroke-linecap="round"/>'
             f'<ellipse cx="0" cy="160" rx="40" ry="52" fill="{c}"/><ellipse cx="0" cy="168" rx="26" ry="36" fill="{lt}"/>'
             f'<path d="M-30 140 Q-60 170 -46 200" stroke="{c}" stroke-width="14" fill="none" stroke-linecap="round"/>'
             f'<path d="M-20 200 Q-30 240 -14 254 M20 200 Q30 240 16 254" stroke="{c}" stroke-width="15" fill="none" stroke-linecap="round"/>'
             f'<circle cx="-40" cy="80" r="18" fill="{c}"/><circle cx="-40" cy="80" r="10" fill="{lt}"/><circle cx="40" cy="80" r="18" fill="{c}"/><circle cx="40" cy="80" r="10" fill="{lt}"/>'
             f'<circle cx="0" cy="84" r="40" fill="{c}"/><path d="M-26 90 Q-30 60 -8 64 Q0 70 8 64 Q30 60 26 90 Q26 118 0 118 Q-26 118 -26 90z" fill="{lt}"/>'
             f'<circle cx="-11" cy="80" r="6" fill="#2a1a10"/><circle cx="11" cy="80" r="6" fill="#2a1a10"/><circle cx="-9" cy="78" r="2" fill="#fff"/><circle cx="13" cy="78" r="2" fill="#fff"/>'
             f'<path d="M-10 100 Q0 110 10 100" stroke="#5a3a1a" stroke-width="4" fill="none" stroke-linecap="round"/>')
    yoyo(k, f"#{mid}", {"rotation": 16, "svgOrigin": "0 0"}, 1.3, start={"rotation": -16, "svgOrigin": "0 0"})
    return G(x, y, s, inner, mid)


def toucan(k, x, y, s=1.0):
    hid = k.id("tc")
    inner = (f'<path d="M-30 -20 L-60 40 L-36 40z" fill="#1a1a2a"/><ellipse cx="0" cy="-50" rx="34" ry="52" fill="#1e1e2e"/>'
             f'<g id="{hid}"><ellipse cx="6" cy="-80" rx="24" ry="30" fill="#ffffff"/><circle cx="6" cy="-104" r="28" fill="#1e1e2e"/>'
             f'<path d="M24 -116 Q110 -120 120 -84 Q90 -92 26 -92z" fill="#ff8a1a"/><path d="M26 -104 Q90 -112 116 -96 Q80 -98 26 -96z" fill="#ffd23a"/>'
             f'<circle cx="16" cy="-110" r="10" fill="#7ad0ff"/><circle cx="18" cy="-110" r="5" fill="#1a1a2a"/><circle cx="19" cy="-112" r="1.8" fill="#fff"/></g>'
             f'<ellipse cx="0" cy="-30" rx="20" ry="14" fill="#ff4a4a" opacity="0.9"/><path d="M-8 0 v-12 M8 0 v-12" stroke="#7ad0ff" stroke-width="5"/>')

    def look(st, t):
        st.tw(f"#{hid}", {"rotation": -14, "svgOrigin": "6 -80", "duration": 0.25, "ease": "power1.out"}, t)
        st.tw(f"#{hid}", {"rotation": 10, "svgOrigin": "6 -80", "duration": 0.3, "ease": "power1.inOut"}, t + 1.0)
        st.tw(f"#{hid}", {"rotation": 0, "svgOrigin": "6 -80", "duration": 0.25, "ease": "power1.inOut"}, t + 2.0)
    every(k, 3.2, k.rnd.uniform(0.2, 1.0), look)
    return G(x, y, s, inner)


def parrot_fly(k, y=260, period=9.0, delay=0.8, cols=("#ff3b3b", "#2f8fff", "#ffd23a")):
    if k.night or wet(k):
        return
    pid, wid = k.id("pa"), k.id("pw")
    c, w, t = cols
    body = (f'<path d="M-50 4 L-140 34 L-126 4 L-140 -10z" fill="{t}"/><path d="M-50 4 L-130 22 L-120 2z" fill="{w}"/>'
            f'<ellipse cx="0" cy="0" rx="58" ry="28" fill="{c}"/><circle cx="52" cy="-14" r="24" fill="{c}"/>'
            f'<path d="M72 -18 Q98 -8 78 8z" fill="#ffe8c8"/><circle cx="58" cy="-20" r="6" fill="#fff"/><circle cx="60" cy="-20" r="3" fill="#1a1a2a"/>'
            f'<g id="{wid}"><path d="M-14 -6 Q-30 -90 40 -66 Q20 -40 14 -6z" fill="{w}"/><path d="M-6 -20 Q-14 -60 26 -56 Q14 -40 10 -16z" fill="{t}"/></g>')
    A(k, "sky", f'<g transform="translate(-220 {y}) scale(0.8)"><g id="{pid}">{body}</g></g>')

    def fly(st, t0, t1):
        t = t0 + delay
        while t < t1:
            st.tw(f"#{pid}", {"x": 0, "y": 0}, t, "set")
            st.tw(f"#{pid}", {"x": 2700, "duration": period, "ease": "none"}, t)
            st.tw(f"#{pid}", {"y": -60, "duration": period / 4, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, t)
            t += period + 2.5
        st.tw(f"#{wid}", {"scaleY": -0.8, "svgOrigin": "0 -6", "duration": 0.2, "yoyo": True, "repeat": nrep(t0, t1, 0.2), "ease": "sine.inOut"}, t0)
    k.anim(fly)


def banana_tree(k, x, y, s=1.0):
    gid = k.id("bn")
    leaves = "".join(big_leaf(k, 0, -330, 0.9, r, c, "banana", sway=False) for r, c in ((-160, "#3a9a3a"), (-20, "#45b04c"), (-120, "#2f8a32"), (-60, "#4fbf4a"), (200, "#3a9a3a")))
    bunch = "".join(f'<path d="M{dx} -300 q-10 40 6 56 q-2 -30 6 -54z" fill="#ffd23a"/>' for dx in (-14, -2, 10, 22))
    inner = (f'<path d="M-24 0 Q-20 -200 -10 -330 L14 -330 Q24 -200 26 0z" fill="#7aa83a"/><path d="M8 -330 L14 -330 Q24 -200 26 0 L10 0z" fill="#5a8a2a"/>'
             + "".join(f'<path d="M-22 {-40 - i * 60} q22 10 46 0" stroke="#5a8a2a" stroke-width="4" fill="none"/>' for i in range(5))
             + f'<g id="{gid}">{leaves}{bunch}<path d="M4 -280 q8 30 0 60" stroke="#8a3a5a" stroke-width="10" stroke-linecap="round"/></g>')
    swing(k, gid, 1.6, "0 -330", 2.6)
    return G(x, y, s, inner)


def lily_pond(k, cx, cy, rx, ry, frog=True):
    out = (f'<ellipse cx="{cx}" cy="{cy + 6}" rx="{rx + 18}" ry="{ry + 12}" fill="#3a8a3a"/>'
           f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#4ab8d8"/><ellipse cx="{cx}" cy="{cy + ry * 0.25:.0f}" rx="{rx * 0.85:.0f}" ry="{ry * 0.6:.0f}" fill="#3aa0c8"/>'
           f'<ellipse cx="{cx - rx * 0.3:.0f}" cy="{cy - ry * 0.4:.0f}" rx="{rx * 0.4:.0f}" ry="8" fill="#fff" opacity="0.25"/>')
    pads = [(cx - rx * 0.55, cy - ry * 0.1), (cx + rx * 0.05, cy + ry * 0.3), (cx + rx * 0.55, cy - ry * 0.15)]
    for i, (px, py) in enumerate(pads):
        out += (f'<g transform="translate({px:.0f} {py:.0f})"><ellipse rx="44" ry="16" fill="#3aa83a"/><path d="M0 0 L40 -6 L40 6z" fill="#3aa0c8"/>'
                f'<ellipse cx="-6" cy="-3" rx="30" ry="9" fill="#5ac84a"/></g>')
        if i == 1:
            out += f'<g transform="translate({px - 20:.0f} {py - 12:.0f})">' + "".join(
                f'<ellipse cx="{10 * math.cos(a):.0f}" cy="{6 * math.sin(a) - 6:.0f}" rx="9" ry="13" fill="#ff9ad8" transform="rotate({math.degrees(a) + 90:.0f} {10 * math.cos(a):.0f} {6 * math.sin(a) - 6:.0f})"/>'
                for a in (0, 1.05, 2.1, 3.14, 4.19, 5.24)) + '<circle cy="-8" r="6" fill="#ffd23a"/></g>'
    A(k, "props", out)
    water_lines(k, [(cx - rx * 0.2, cy + ry * 0.5, 60), (cx + rx * 0.35, cy + ry * 0.45, 50), (cx - rx * 0.6, cy + ry * 0.4, 40)], layer="props")
    if frog:
        fid = k.id("fg")
        fr = ('<ellipse cx="0" cy="-22" rx="30" ry="22" fill="#5ac83a"/><ellipse cx="0" cy="-16" rx="20" ry="12" fill="#c8f08a"/>'
              '<circle cx="-14" cy="-44" r="12" fill="#5ac83a"/><circle cx="14" cy="-44" r="12" fill="#5ac83a"/><circle cx="-14" cy="-46" r="7" fill="#fff"/><circle cx="14" cy="-46" r="7" fill="#fff"/>'
              '<circle cx="-13" cy="-46" r="3.5" fill="#1a2a1a"/><circle cx="15" cy="-46" r="3.5" fill="#1a2a1a"/><path d="M-12 -28 Q0 -20 12 -28" stroke="#2a6a2a" stroke-width="3" fill="none"/>'
              '<ellipse cx="-26" cy="-4" rx="14" ry="6" fill="#4ab02a"/><ellipse cx="26" cy="-4" rx="14" ry="6" fill="#4ab02a"/>')
        (ax, ay), (bx, by) = pads[0], pads[2]
        A(k, "props", f'<g transform="translate({ax:.0f} {ay:.0f})"><g id="{fid}">{fr}</g></g>')

        def hop(st, t0, t1):
            t, side = t0 + 0.8, 0
            while t < t1:
                tx = (bx - ax) if side == 0 else 0
                ty = (by - ay) if side == 0 else 0
                st.tw(f"#{fid}", {"x": (bx - ax) / 2, "y": (by - ay) / 2 - 110, "duration": 0.35, "ease": "power1.out"}, t)
                st.tw(f"#{fid}", {"x": tx, "y": ty, "duration": 0.35, "ease": "power1.in"}, t + 0.35)
                side = 1 - side
                t += 3.0
        k.anim(hop)


def snake(k, x, y, s=1.0):
    gid, tg = k.id("sk"), k.id("tg")
    inner = (f'<path d="M0 0 Q-40 40 0 80 Q40 120 0 160 Q-30 190 -6 214" stroke="#4ac83a" stroke-width="26" fill="none" stroke-linecap="round"/>'
             f'<path d="M0 0 Q-40 40 0 80 Q40 120 0 160 Q-30 190 -6 214" stroke="#ffe066" stroke-width="8" fill="none" stroke-dasharray="14 22" stroke-linecap="round"/>'
             f'<ellipse cx="-4" cy="236" rx="26" ry="30" fill="#4ac83a"/><g id="{tg}"><path d="M-4 264 l0 18 l-6 8 M-4 282 l6 8" stroke="#ff3b5a" stroke-width="3" fill="none" stroke-linecap="round"/></g>'
             f'<circle cx="-14" cy="238" r="7" fill="#fff"/><circle cx="8" cy="238" r="7" fill="#fff"/><circle cx="-13" cy="240" r="3.5" fill="#1a1a1a"/><circle cx="9" cy="240" r="3.5" fill="#1a1a1a"/>'
             f'<ellipse cx="-18" cy="254" rx="6" ry="3" fill="#ff8aa8" opacity="0.7"/><ellipse cx="12" cy="254" rx="6" ry="3" fill="#ff8aa8" opacity="0.7"/>')
    swing(k, gid, 7, "0 0", 1.8)
    yoyo(k, f"#{tg}", {"scaleY": 0.2, "svgOrigin": "-4 264"}, 0.15)
    return G(x, y, s, inner, gid)


def eyes_in_bush(k, pts):
    """at night a little monkey peeks out of the bush, ducks down, peeks again (friendly, never glowing eyes)"""
    if not k.night:
        return
    for (x, y) in pts:
        eid = k.id("ey")
        A(k, "props", f'<g id="{eid}"><circle cx="{x - 24}" cy="{y - 6}" r="10" fill="#8a5a34"/><circle cx="{x + 24}" cy="{y - 6}" r="10" fill="#8a5a34"/>'
                      f'<circle cx="{x}" cy="{y}" r="24" fill="#8a5a34"/><ellipse cx="{x}" cy="{y + 6}" rx="17" ry="14" fill="#f0cfa4"/>'
                      f'<circle cx="{x - 7}" cy="{y - 2}" r="4" fill="#2a1a12"/><circle cx="{x + 7}" cy="{y - 2}" r="4" fill="#2a1a12"/>'
                      f'<circle cx="{x - 6}" cy="{y - 3.5}" r="1.4" fill="#fff"/><circle cx="{x + 8}" cy="{y - 3.5}" r="1.4" fill="#fff"/>'
                      f'<path d="M{x - 6} {y + 9} Q{x} {y + 14} {x + 6} {y + 9}" fill="none" stroke="#6a3a22" stroke-width="2.5" stroke-linecap="round"/></g>')

        def peek(st, t, eid=eid):
            st.tw(f"#{eid}", {"y": 30, "duration": 0.25, "ease": "power2.in", "yoyo": True, "repeat": 1, "repeatDelay": 0.6}, t)
        every(k, 3.0 + k.rnd.uniform(0, 1), k.rnd.uniform(0.4, 1.8), peek)


@bgkit.theme("jungle", weathers=("clear", "cloudy", "windy", "rain"), arrangements=2)
def jungle(k):
    k.sky()
    haze = "#d8f4e0" if k.time != "night" else "#7a8ab8"
    A(k, "far", f'<path d="M0 760 L0 560 Q120 470 240 540 Q330 400 470 520 Q600 610 760 560 Q900 450 1040 560 Q1200 620 1340 520 Q1480 420 1620 540 Q1760 600 1920 500 L1920 760z" fill="{mix("#5ab88a", haze, 0.45)}"/>')
    A(k, "far", far_blobs(k, 720, [mix(c, haze, 0.35) for c in ("#4fae6a", "#5ac078", "#3f9a5a")], (50, 90)))
    A(k, "far", far_blobs(k, 800, ["#3f9a4a", "#4fb058", "#358a40"], (55, 95)))
    k.ground(852, ("#6cc04a", "#3f9a32"), flowers=False, wave=14)
    if k.arr == 0:
        A(k, "props", big_oak(k, 150, 990, 1.05, JG, hole=False, branch=1))
        A(k, "props", monkey(k, 150 + 400, 990 - 1.05 * 696, 0.85))
        A(k, "props", vine(k, 260, 520) + vine(k, 400, 330) + vine(k, 1000, 250) + vine(k, 1240, 380) + vine(k, 760, 300))
        A(k, "mid", k.tree(1620, 880, 1.0, "palm") + k.tree(1470, 860, 0.7, "palm"))
        A(k, "props", k.tree(1840, 960, 1.15, "palm"))
        A(k, "props", stump(1500, 990, 0.75) + toucan(k, 1500, 990 - 88, 0.9))
        A(k, "props", hibiscus_bush(k, 420, 1050, 0.9) + hibiscus_bush(k, 1700, 1080, 1.0, ("#ff5ac8", "#ffd23a", "#ff3b6a")))
        eyes_in_bush(k, [(400, 990), (1680, 1010)])
        A(k, "front", big_leaf(k, -40, 1110, 1.0, -55, "#2f8a32", "monstera") + big_leaf(k, 1960, 1110, 1.2, -135, "#3a9a3a"))
    else:
        A(k, "mid", banana_tree(k, 380, 870, 1.0) + k.tree(1550, 870, 0.8, "palm"))
        A(k, "props", big_oak(k, 1780, 990, 1.0, JG, hole=True, branch=-1))
        A(k, "props", snake(k, 1780 - 330, 990 - 700, 0.8))
        A(k, "props", vine(k, 1660, 420) + vine(k, 620, 300) + vine(k, 880, 220) + vine(k, 1180, 320) + vine(k, 80, 460))
        lily_pond(k, 250, 975, 290, 70)
        A(k, "props", hibiscus_bush(k, 1560, 1060, 0.9))
        A(k, "props", fern(k, 560, 1000, 0.7, "#3fae4a") + fern(k, 1470, 950, 0.6, "#3fae4a", flip=True))
        eyes_in_bush(k, [(1540, 1000)])
        A(k, "front", big_leaf(k, 1960, 1110, 0.9, -118, "#2f8a32", "monstera") + big_leaf(k, -40, 1110, 1.1, -40, "#3a9a3a"))
    parrot_fly(k, 250 if k.arr == 0 else 200)
    k.butterflies(3, ("#3a8aff", "#ff5ac8", "#ffd23a"))
    if k.night:
        k.fireflies(22)


# ============================================================================================ water bits shared by the next themes
def mountain_range(base, peaks, col, shade, cap="#ffffff", capf=0.3):
    out = ""
    for (x, top, w) in peaks:
        h = base - top
        out += (f'<path d="M{x - w} {base} Q{x - w * 0.45:.0f} {top + h * 0.3:.0f} {x - 16} {top + 10} Q{x} {top - 4} {x + 16} {top + 10} '
                f'Q{x + w * 0.45:.0f} {top + h * 0.3:.0f} {x + w} {base}z" fill="{col}"/>'
                f'<path d="M{x + 4} {top + 2} Q{x + w * 0.45:.0f} {top + h * 0.3:.0f} {x + w} {base} L{x + w * 0.2:.0f} {base} Q{x + w * 0.12:.0f} {top + h * 0.45:.0f} {x + 4} {top + 2}z" fill="{shade}"/>')
        if cap:
            f = capf
            yb = top + h * f
            xl, xr = x - w * f * 0.78, x + w * f * 0.78
            out += (f'<path d="M{x - 16} {top + 10} Q{x} {top - 4} {x + 16} {top + 10} Q{x + w * f * 0.4:.0f} {top + h * f * 0.4:.0f} {xr:.0f} {yb:.0f} '
                    f'Q{x + w * 0.15:.0f} {yb - 22:.0f} {x + w * 0.08:.0f} {yb + 8:.0f} Q{x:.0f} {yb - 26:.0f} {x - w * 0.07:.0f} {yb + 12:.0f} '
                    f'Q{x - w * 0.14:.0f} {yb - 18:.0f} {xl:.0f} {yb:.0f} Q{x - w * f * 0.4:.0f} {top + h * f * 0.4:.0f} {x - 16} {top + 10}z" fill="{cap}"/>'
                    f'<path d="M{x + 6} {top + 4} Q{x + w * f * 0.4:.0f} {top + h * f * 0.4:.0f} {xr:.0f} {yb:.0f} Q{x + w * 0.15:.0f} {yb - 22:.0f} {x + w * 0.08:.0f} {yb + 8:.0f} '
                    f'Q{x + w * 0.04:.0f} {top + h * f * 0.5:.0f} {x + 6} {top + 4}z" fill="#d8e4f4"/>')
    return out


def duck(k, x, y, s=1.0, col="#ffd23a", swim=150, period=6.0, babies=0, frozen=False):
    did = k.id("du")
    one = lambda dx, sc, c: (f'<g transform="translate({dx} 0) scale({sc})"><ellipse cx="0" cy="-12" rx="40" ry="20" fill="{c}"/><path d="M-36 -18 L-52 -30 L-40 -8z" fill="{c}"/>'
                             f'<circle cx="28" cy="-38" r="17" fill="{c}"/><path d="M42 -40 l18 4 l-18 6z" fill="#ff8a1a"/><circle cx="32" cy="-42" r="3.2" fill="#222"/>'
                             f'<path d="M-14 -22 Q0 -32 14 -20" fill="{mix(c, "#000000", 0.12)}"/><ellipse cx="0" cy="-2" rx="44" ry="6" fill="#fff" opacity="0.35"/></g>')
    inner = one(0, 1.0, col) + "".join(one(-80 - i * 56, 0.5, "#ffe680") for i in range(babies))
    if not frozen:
        yoyo(k, f"#{did}", {"x": swim}, period, 0.0)
        bob = k.id("db")
        yoyo(k, f"#{bob}", {"y": -4}, 0.7)
        return G(x, y, s, f'<g id="{bob}">{inner}</g>', did)
    return G(x, y, s, inner)


def rowboat(k, x, y, s=1.0, col="#ff5a4a", bob=True):
    bid = k.id("rw")
    inner = (f'<path d="M-130 -40 L130 -40 Q118 10 70 16 L-80 16 Q-124 10 -130 -40z" fill="{col}"/>'
             f'<path d="M-128 -28 L128 -28 L124 -16 L-124 -16z" fill="#fff"/><path d="M-130 -40 L130 -40 L126 -48 L-126 -48z" fill="{mix(col, "#000000", 0.25)}"/>'
             f'<path d="M-40 -48 L60 -84" stroke="#c8884a" stroke-width="8" stroke-linecap="round"/><ellipse cx="68" cy="-87" rx="18" ry="8" fill="#c8884a" transform="rotate(-20 68 -87)"/>'
             f'<ellipse cx="0" cy="18" rx="140" ry="8" fill="#fff" opacity="0.3"/>')
    if bob:
        yoyo(k, f"#{bid}", {"y": -6, "rotation": 2.5, "svgOrigin": "0 0"}, 1.4, 0, start={"rotation": -2, "svgOrigin": "0 0"})
    return G(x, y, s, inner, bid)


def canoe(k, x, y, s=1.0, col="#ffb02a", drift=220, frozen=False):
    cid, pid = k.id("cn"), k.id("cp")
    inner = (f'<path d="M-170 -36 Q0 -10 170 -36 Q150 14 0 18 Q-150 14 -170 -36z" fill="{col}"/>'
             f'<path d="M-170 -36 Q0 -10 170 -36 Q160 -22 0 -2 Q-160 -22 -170 -36z" fill="{mix(col, "#ffffff", 0.3)}"/>'
             f'<path d="M-150 -16 Q0 6 150 -16" stroke="{mix(col, "#a03a00", 0.4)}" stroke-width="5" fill="none"/>'
             f'<g id="{pid}"><path d="M-30 -80 L40 30" stroke="#8a5a34" stroke-width="8" stroke-linecap="round"/><ellipse cx="44" cy="40" rx="10" ry="22" fill="#8a5a34" transform="rotate(-30 44 40)"/></g>'
             f'<ellipse cx="0" cy="20" rx="180" ry="8" fill="#fff" opacity="0.3"/>')
    if not frozen:
        yoyo(k, f"#{cid}", {"x": drift}, 7.0, 0)
        swing(k, pid, 8, "0 -20", 1.2)
    return G(x, y, s, inner, cid)


def log_cabin(k, x, y, s=1.0):
    snow = k.weather == "snow"
    win = "#ffd86a" if k.night else "#bfe6ff"
    logs = "".join(f'<rect x="-190" y="{-40 - i * 34}" width="380" height="32" rx="16" fill="{"#b07444" if i % 2 else "#a06838"}"/>' for i in range(7))
    ends = "".join(f'<circle cx="{sx}" cy="{-24 - i * 34}" r="15" fill="#e8c08a"/><circle cx="{sx}" cy="{-24 - i * 34}" r="6" fill="#c89a62"/>' for i in range(7) for sx in (-196, 196))
    roof = "#5a6a8a" if not snow else "#ffffff"
    inner = (f'<rect x="90" y="-380" width="44" height="120" fill="#8a7a8a"/><rect x="84" y="-390" width="56" height="18" rx="4" fill="#6a5a6a"/>'
             f'{logs}{ends}<path d="M-230 -240 L0 -380 L230 -240z" fill="{roof}"/>'
             f'<path d="M-180 -246 L0 -356 L180 -246z" fill="#c08850"/><circle cx="0" cy="-290" r="22" fill="{win}" stroke="#7a4a28" stroke-width="6"/>'
             f'<path d="M-244 -232 L0 -392 L244 -232" fill="none" stroke="{mix(roof, "#000000", 0.25) if not snow else "#e0e8f4"}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<rect x="-40" y="-150" width="80" height="150" rx="10" fill="#7a4a28"/><circle cx="24" cy="-74" r="6" fill="#ffd23a"/>'
             + "".join(f'<rect x="{wx}" y="-170" width="70" height="70" rx="8" fill="{win}" stroke="#7a4a28" stroke-width="8"/><path d="M{wx + 35} -170 v70 M{wx} -135 h70" stroke="#7a4a28" stroke-width="5"/>'
                       for wx in (-160, 90))
             + f'<rect x="-210" y="-6" width="420" height="12" rx="6" fill="#7a4a28"/>')
    if snow:
        inner += '<path d="M-150 -180 Q-125 -196 -90 -180z M100 -180 Q125 -196 160 -180z" fill="#fff"/>'
    if k.night:
        A(k, "lights", G(x, y, s, "".join(f'<rect x="{wx}" y="-170" width="70" height="70" rx="8" fill="#ffd86a" opacity="0.9"/>' for wx in (-160, 90))
                         + '<circle cx="0" cy="-290" r="20" fill="#ffd86a" opacity="0.9"/>')
          + glow(k, x - 125 * s, y - 135 * s, 120 * s, "#ffd86a", 0.4) + glow(k, x + 125 * s, y - 135 * s, 120 * s, "#ffd86a", 0.4))
    smoke(k, x + 112 * s, y - 400 * s, s, "#ffffff" if not k.night else "#9aa4c8", 4, 3.2)
    return G(x, y, s, inner)


def lake_scene(k, top=722, peaks=None, frozen=False):
    """mountains + far shore + lake with mirrored reflection; returns nothing (adds to far)"""
    snow = k.weather == "snow"
    haze = {"morning": "#ffe0c8", "sunset": "#ffb090", "night": "#4a5a9a"}.get(k.time, "#dfeefc")
    m1, m1s = mix("#a8b8e0", haze, 0.3), mix("#8a9cd0", haze, 0.25)
    m2, m2s = mix("#7f9cd0", haze, 0.15), mix("#6684bc", haze, 0.1)
    back = mountain_range(top + 10, peaks[0], m1, m1s, capf=0.5 if snow else 0.3)
    front = mountain_range(top + 10, peaks[1], m2, m2s, capf=0.55 if snow else 0.32)
    shore_col = "#4a9a5a" if not snow else "#e4ecf6"
    pines = far_pines(k, top + 4, ("#3a8a54" if not snow else "#c8d8ea",), 1, (34, 70), x0=-20, x1=1940).rsplit("<rect", 1)[0]
    shore = f'<rect x="-10" y="{top - 8}" width="1940" height="18" fill="{shore_col}"/>'
    A(k, "far", back + front + pines + shore)
    lid, cid = k.id("lk"), k.id("lc")
    lc = ("#e8f4fc", "#c4dcf0") if frozen else ("#8ad8f4", "#3a9ad4")
    k.defs_add(grad(lid, list(lc)) + f'<clipPath id="{cid}"><rect x="-10" y="{top}" width="1940" height="{1080 - top}"/></clipPath>')
    refl = f'<g clip-path="url(#{cid})"><g transform="matrix(1 0 0 -1 0 {2 * top + 16})" opacity="{0.18 if frozen else 0.3}">{back}{front}{pines}</g></g>'
    A(k, "far", f'<rect x="-10" y="{top}" width="1940" height="{1080 - top}" fill="url(#{lid})"/>{refl}')
    pts = [(k.rnd.uniform(40, 1880), k.rnd.uniform(top + 14, top + 130), k.rnd.uniform(40, 110)) for _ in range(16)]
    water_lines(k, pts, "#ffffff", 0.7 if not frozen else 0.9, 4, 50 if not frozen else 0, layer="far")
    if k.night:
        streak = "".join(f'<path d="M{1560 - w / 2:.0f} {yy:.0f} h{w:.0f}" stroke="#fff4c4" stroke-width="4" stroke-linecap="round" opacity="0.3"/>'
                         for yy, w in ((top + 8, 90), (top + 20, 60), (top + 33, 110)))
        rid = k.id("mr")
        A(k, "lights", f'<g id="{rid}">{streak}</g>')
        yoyo(k, f"#{rid}", {"opacity": 0.4, "x": 10}, 1.1)


def dock(k, near=(1590, 880, 270), far=(1500, 765, 140)):   # starts at the shore, runs out over the water
    (nx, ny, nw), (fx, fy, fw) = near, far
    snow = k.weather == "snow"
    deck, side, post = "#c8905a", "#9a6438", "#7a4a28"
    out = ""
    for px in (fx - fw / 2 + 8, fx + fw / 2 - 8):
        out += f'<rect x="{px - 7:.0f}" y="{fy - 4}" width="14" height="44" fill="{post}"/>'
    mx, my, mw = (nx + fx) / 2, (ny + fy) / 2, (nw + fw) / 2
    for px in (mx - mw / 2 + 10, mx + mw / 2 - 10):
        out += f'<rect x="{px - 9:.0f}" y="{my - 4:.0f}" width="18" height="56" fill="{post}"/>'
    out += (f'<path d="M{fx - fw / 2:.0f} {fy} L{nx - nw / 2:.0f} {ny} L{nx - nw / 2:.0f} {ny + 22} L{fx - fw / 2:.0f} {fy + 12}z" fill="{side}"/>'
            f'<path d="M{fx - fw / 2:.0f} {fy} L{fx + fw / 2:.0f} {fy} L{nx + nw / 2:.0f} {ny} L{nx - nw / 2:.0f} {ny}z" fill="{deck}"/>'
            f'<path d="M{fx - fw / 2:.0f} {fy} L{fx + fw / 2:.0f} {fy} L{fx + fw / 2:.0f} {fy + 12} L{fx - fw / 2:.0f} {fy + 12}z" fill="{side}"/>')
    for i in range(1, 9):
        f = (i / 9) ** 1.4
        yy = fy + (ny - fy) * f
        hw = (fw + (nw - fw) * f) / 2
        cx = fx + (nx - fx) * f
        out += f'<path d="M{cx - hw:.0f} {yy:.0f} L{cx + hw:.0f} {yy:.0f}" stroke="#a87444" stroke-width="{2 + 3 * f:.1f}"/>'
    if snow:     # snow down the middle of the deck, wood edges still showing
        out += (f'<path d="M{fx - fw * 0.32:.0f} {fy + 2} Q{fx:.0f} {fy - 4} {fx + fw * 0.32:.0f} {fy + 2} L{nx + nw * 0.34:.0f} {ny - 2} '
                f'Q{nx:.0f} {ny - 14} {nx - nw * 0.34:.0f} {ny - 2}z" fill="#f6faff"/>'
                f'<path d="M{nx - nw * 0.34:.0f} {ny - 2} Q{nx:.0f} {ny - 14} {nx + nw * 0.34:.0f} {ny - 2} Q{nx:.0f} {ny + 8} {nx - nw * 0.34:.0f} {ny - 2}z" fill="#dfe9f6"/>')
    out += f'<rect x="{fx - fw / 2 - 2:.0f}" y="{fy - 70}" width="12" height="74" fill="{post}"/><rect x="{nx - nw / 2 - 4:.0f}" y="{ny - 90}" width="18" height="100" fill="{post}"/>'
    return out


@bgkit.theme("mountain_lake", weathers=("clear", "cloudy", "windy", "rain", "snow"), arrangements=2)
def mountain_lake(k):
    snow = k.weather == "snow"
    frozen = snow
    k.sky(horizon=700)
    if k.arr == 0:
        peaks = ([(260, 330, 330), (980, 250, 380), (1720, 300, 360)], [(620, 380, 330), (1320, 330, 350), (1960, 430, 300), (-40, 450, 260)])
    else:
        peaks = ([(520, 280, 360), (1300, 320, 330), (1900, 380, 300)], [(130, 400, 300), (900, 340, 360), (1560, 420, 330)])
    lake_scene(k, 722, peaks, frozen)
    A(k, "mid", f'<path d="{wave_path(846, 8, 6, phase=0.7)}" fill="{"#e8d4a8" if not snow else "#f4f8ff"}"/>')
    k.ground(866, ("#8ed25e", "#5aa83c"), flowers=True, wave=8)
    if k.arr == 0:
        A(k, "props", dock(k))
        if not frozen:
            A(k, "mid", rowboat(k, 1700, 800, 0.75))
            A(k, "mid", duck(k, 760, 790, 0.8, babies=2, swim=220, period=7))
            fish_jump(k, 1080, 812, 0.7, period=3.8, offset=0.5, layer="mid")
            fish_jump(k, 420, 830, 0.6, "#ffb02a", period=4.6, offset=2.4, layer="mid", dir_=-1)
        A(k, "props", lantern_post(k, 1440, 772, 0.55))
        A(k, "props", pine(k, 300, 920, 0.9) + pine(k, 110, 990, 1.3))
        A(k, "props", rock(480, 1000, 0.6, "#a9a6c0", snow, moss=not snow) + rock(1800, 1060, 0.8, "#b4aac8", snow))
        if not snow:
            A(k, "props", reeds(k, 540, 900, 0.6) + reeds(k, 1380, 905, 0.55) + grass_clump(k, 1880, 1000, 1.1))
    else:
        A(k, "props", log_cabin(k, 250, 905, 0.95))
        if not frozen:
            A(k, "mid", canoe(k, 860, 800, 0.7))
            A(k, "mid", duck(k, 1300, 770, 0.6, "#ffffff", swim=-180, period=8))
            fish_jump(k, 1150, 830, 0.7, period=3.6, offset=1.0, layer="mid")
        A(k, "props", pine(k, 1600, 940, 1.0) + pine(k, 1900, 920, 0.85) + pine(k, 1770, 1010, 1.35))
        A(k, "props", rock(1450, 1010, 0.55, "#a9a6c0", snow, moss=not snow) + rock(520, 1040, 0.5, "#b4aac8", snow))
        A(k, "props", lantern(k, 470, 905, 0.9))
        if not snow:
            A(k, "props", reeds(k, 1380, 900, 0.55) + grass_clump(k, 620, 1000, 0.9))
    if not wet(k) and not k.night:
        dragonflies(k, [(700, 840), (1250, 820)])
    k.butterflies(2)
    if k.night:
        k.fireflies(14)


# ============================================================================================ RIVER + BRIDGE
def river(k, left, right, cols=("#8ad8f4", "#3a9ad4"), flows=(), bank="#7ab84a"):
    """left/right: bank path segments (from the far end to the bottom), as 'M x y C ...' and 'L x y C ...' pieces"""
    rid = k.id("rv")
    snow = k.weather == "snow"
    if snow:
        cols = ("#cfe6f6", "#8ac0e4")
    k.defs_add(grad(rid, list(cols)))
    d = left + " " + right + "z"
    out = f'<path d="{d}" fill="{bank if not snow else "#dfe8f4"}" transform="translate(0 8)"/><path d="{d}" fill="url(#{rid})"/>'
    for i, fp in enumerate(flows):
        fid = k.id("rf")
        out += f'<path id="{fid}" d="{fp}" fill="none" stroke="#ffffff" stroke-width="{4 + i % 2 * 2}" stroke-linecap="round" stroke-dasharray="{30 + i * 7} {70 + i * 11}" opacity="0.65"/>'
        flow(k, f"#{fid}", 60 + i * 10)
    A(k, "ground", out)


def arch_footbridge(k, x0, x1, y, peak=130, col="#c8884a"):
    snow = k.weather == "snow"
    dk, lt = mix(col, "#000000", 0.25), mix(col, "#ffffff", 0.25)
    mx = (x0 + x1) / 2
    out = (f'<path d="M{x0} {y} Q{mx} {y - peak * 2} {x1} {y} L{x1} {y + 30} Q{mx} {y - peak * 2 + 50} {x0} {y + 30}z" fill="{col}"/>'
           f'<path d="M{x0} {y + 18} Q{mx} {y - peak * 2 + 36} {x1} {y + 18} L{x1} {y + 30} Q{mx} {y - peak * 2 + 50} {x0} {y + 30}z" fill="{dk}"/>')
    posts = ""
    n = 9
    for i in range(n):
        t = i / (n - 1)
        px = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1
        py = (1 - t) ** 2 * y + 2 * (1 - t) * t * (y - peak * 2) + t * t * y
        posts += f'<rect x="{px - 6:.0f}" y="{py - 64:.0f}" width="12" height="68" rx="4" fill="{dk}"/>'
    rail = f'<path d="M{x0} {y - 60} Q{mx} {y - peak * 2 - 60} {x1} {y - 60}" stroke="{lt}" stroke-width="12" fill="none" stroke-linecap="round"/>'
    rail2 = f'<path d="M{x0} {y - 30} Q{mx} {y - peak * 2 - 30} {x1} {y - 30}" stroke="{col}" stroke-width="7" fill="none"/>'
    out = posts + rail2 + out + rail
    if snow:
        out += f'<path d="M{x0} {y - 4} Q{mx} {y - peak * 2 - 4} {x1} {y - 4}" stroke="#fff" stroke-width="9" fill="none"/><path d="M{x0} {y - 66} Q{mx} {y - peak * 2 - 66} {x1} {y - 66}" stroke="#fff" stroke-width="6" fill="none"/>'
    for ex in (x0, x1):
        out += lantern(k, ex, y - 64, 0.8) if k.night or k.time == "sunset" else ""
    return out


def stone_bridge(k, x0, x1, y, h=110, hole=(0.25, 0.75)):
    snow = k.weather == "snow"
    c, dk, lt = "#c4bccc", "#a49cb0", "#ddd6e4"
    a0, a1 = x0 + (x1 - x0) * hole[0], x0 + (x1 - x0) * hole[1]
    ar = (a1 - a0) / 2
    am = (a0 + a1) / 2
    wid = k.id("sbw")
    k.defs_add(grad(wid, ["#2a6a9a", "#4aa8d8"]))
    out = (f'<path d="M{a0:.0f} {y} L{a0:.0f} {y - h * 0.35:.0f} Q{am:.0f} {y - h * 1.0:.0f} {a1:.0f} {y - h * 0.35:.0f} L{a1:.0f} {y}z" fill="url(#{wid})"/>'
           f'<path d="M{x0} {y + 6} L{x0} {y - h} Q{(x0 + x1) / 2:.0f} {y - h - 30} {x1} {y - h} L{x1} {y + 6} L{a1:.0f} {y + 6} L{a1:.0f} {y - h * 0.35:.0f} '
           f'Q{am:.0f} {y - h * 1.0:.0f} {a0:.0f} {y - h * 0.35:.0f} L{a0:.0f} {y + 6}z" fill="{c}"/>')
    # stones
    for row in range(max(1, int((h - 30) / 26))):
        yy = y - h + 18 + row * 26
        off = 0 if row % 2 else 28
        xx = x0 + off
        while xx < x1 - 30:
            if not (a0 - 10 < xx + 20 < a1 + 10 and yy > y - h * 0.75):
                out += f'<rect x="{xx + 4:.0f}" y="{yy:.0f}" width="48" height="20" rx="8" fill="{lt if (row + int(xx)) % 3 else dk}" opacity="0.7"/>'
            xx += 56
    out += (f'<path d="M{a0:.0f} {y - h * 0.35:.0f} Q{am:.0f} {y - h * 1.0:.0f} {a1:.0f} {y - h * 0.35:.0f}" stroke="{dk}" stroke-width="12" fill="none"/>'
            f'<path d="M{x0 - 10} {y - h - 6} Q{(x0 + x1) / 2:.0f} {y - h - 36} {x1 + 10} {y - h - 6} L{x1 + 10} {y - h + 10} Q{(x0 + x1) / 2:.0f} {y - h - 20} {x0 - 10} {y - h + 10}z" fill="{dk}"/>')
    if snow:
        out += f'<path d="M{x0 - 10} {y - h - 6} Q{(x0 + x1) / 2:.0f} {y - h - 36} {x1 + 10} {y - h - 6} Q{(x0 + x1) / 2:.0f} {y - h - 52} {x0 - 10} {y - h - 6}z" fill="#fff"/>'
    fl = k.id("sbf")
    out += f'<path id="{fl}" d="M{am - ar * 0.6:.0f} {y - 10} h{ar * 1.2:.0f} M{am - ar * 0.4:.0f} {y - 30} h{ar * 0.8:.0f}" stroke="#fff" stroke-width="4" stroke-dasharray="20 30" opacity="0.6"/>'
    flow(k, f"#{fl}", 40)
    return out


def willow(k, x, y, s=1.0):
    snow = k.weather == "snow"
    c, lt, dk = ("#8ccf5a", "#a8e070", "#6ab43e") if not snow else ("#e8f0fa", "#ffffff", "#cfdcec")
    gid = k.id("wi")
    trunk = ('<path d="M-40 0 Q-70 6 -90 16 Q-50 -6 -34 -30 Q-20 -200 -60 -330 L-20 -340 Q10 -250 20 -340 L60 -330 Q30 -200 36 -30 Q52 -6 92 14 Q70 6 40 0z" fill="#8a6a44"/>'
             '<path d="M20 -340 L60 -330 Q30 -200 36 -30 Q52 -6 92 14 Q70 6 40 0 L16 -4 Q20 -200 20 -340z" fill="#6e5236" opacity="0.8"/>')
    dome = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{cc}"/>' for cx, cy, r, cc in
                   ((-120, -360, 120, dk), (120, -370, 130, dk), (0, -430, 160, c), (-60, -470, 100, lt), (80, -460, 90, lt)))
    strands = ""
    for i in range(22):
        sx = -230 + i * 22
        top = -380 + abs(sx) * 0.35
        ln = k.rnd.uniform(220, 330)
        strands += f'<path d="M{sx} {top:.0f} Q{sx + 12} {top + ln * 0.5:.0f} {sx - 4} {top + ln:.0f}" stroke="{(c, dk, lt)[i % 3] if not snow else ("#9a7a54", "#87683f")[i % 2]}" stroke-width="{(16 if i % 2 else 12) if not snow else (6 if i % 2 else 4)}" fill="none" stroke-linecap="round"/>'
    swing(k, gid, 2.0, "0 -400", 2.6)
    return G(x, y, s, trunk + f'<g id="{gid}">{dome}{strands}</g>')


def watermill(k, x, y, s=1.0, wheel_side=1):
    snow = k.weather == "snow"
    wid = k.id("wm")
    win = "#ffd86a" if k.night else "#bfe6ff"
    spokes = "".join(f'<g transform="rotate({a})"><rect x="-4" y="-96" width="8" height="96" fill="#7a4a28"/><rect x="-16" y="-110" width="32" height="26" rx="4" fill="#a86a34"/></g>' for a in range(0, 360, 45))
    wheel = (f'<g transform="translate({wheel_side * 200} -120)"><g id="{wid}"><circle r="100" fill="none" stroke="#8a5a34" stroke-width="14"/>{spokes}'
             f'<circle r="18" fill="#6a4226"/></g></g>')
    inner = (f'<rect x="-170" y="-280" width="340" height="280" rx="8" fill="#f4e6cc"/><rect x="90" y="-280" width="80" height="280" fill="#000" opacity="0.06"/>'
             f'<path d="M-200 -270 L0 -400 L200 -270z" fill="{"#c8524a" if not snow else "#ffffff"}"/><path d="M-200 -270 L0 -400 L200 -270" stroke="{"#a03a34" if not snow else "#dfe8f4"}" stroke-width="12" fill="none" stroke-linejoin="round"/>'
             f'<rect x="-40" y="-130" width="80" height="130" rx="40" fill="#8a5a34"/>'
             f'<rect x="-140" y="-220" width="70" height="70" rx="8" fill="{win}" stroke="#fff" stroke-width="8"/><rect x="70" y="-220" width="70" height="70" rx="8" fill="{win}" stroke="#fff" stroke-width="8"/>'
             f'<circle cx="0" cy="-320" r="22" fill="{win}" stroke="#fff" stroke-width="6"/>{wheel}')
    spin(k, f"#{wid}", 40 * wheel_side)
    if k.night:
        A(k, "lights", G(x, y, s, '<rect x="-140" y="-220" width="70" height="70" rx="8" fill="#ffd86a" opacity="0.85"/><rect x="70" y="-220" width="70" height="70" rx="8" fill="#ffd86a" opacity="0.85"/>'
                         '<circle cx="0" cy="-320" r="20" fill="#ffd86a" opacity="0.85"/>')
          + glow(k, x - 105 * s, y - 185 * s, 100 * s, "#ffd86a", 0.4) + glow(k, x + 105 * s, y - 185 * s, 100 * s, "#ffd86a", 0.4))
    return G(x, y, s, inner)


def bench(x, y, s=1.0, snow=False):
    inner = ('<rect x="-110" y="-120" width="220" height="22" rx="8" fill="#c8884a"/><rect x="-110" y="-90" width="220" height="22" rx="8" fill="#c8884a"/>'
             '<rect x="-120" y="-56" width="240" height="20" rx="8" fill="#b07444"/><path d="M-90 -40 v40 M90 -40 v40 M-90 -120 v84 M90 -120 v84" stroke="#5a5a6a" stroke-width="10" stroke-linecap="round"/>')
    if snow:
        inner += '<rect x="-120" y="-64" width="240" height="12" rx="6" fill="#fff"/><rect x="-110" y="-128" width="220" height="10" rx="5" fill="#fff"/>'
    return G(x, y, s, inner)


@bgkit.theme("river_bridge", weathers=("clear", "cloudy", "windy", "rain", "snow"), arrangements=2)
def river_bridge(k):
    snow = k.weather == "snow"
    k.sky()
    k.far_hills(700, ["#b8e68a", "#a2d878"] if not snow else ["#e8f0fa", "#dce6f2"])
    if not snow:
        k.far_trees(790, ("#6abb52", "#58a846")) if k.arr == 1 else None
    k.ground(845, ("#9adc64", "#5fb63e"), flowers=True, wave=10)
    if k.arr == 0:
        A(k, "far", far_blobs(k, 800, ["#8ccf6a", "#7cc25c", "#9ad874"], (40, 70)))
        river(k, "M1220 842 C1240 920 1370 960 1400 1090", "L1940 1090 L1940 1030 C1780 980 1400 900 1320 842",
              flows=("M1270 846 C1300 910 1480 980 1600 1090", "M1300 850 C1380 920 1640 990 1800 1090", "M1250 850 C1280 920 1400 990 1480 1090"))
        A(k, "props", arch_footbridge(k, 1330, 1760, 965, 80))
        A(k, "props", willow(k, 230, 960, 1.05))
        if not snow:
            A(k, "props", duck(k, 1560, 1060, 0.7, swim=90, period=4.5))
            fish_jump(k, 1520, 900, 0.5, period=4.0, offset=1.2)
            A(k, "props", reeds(k, 1880, 1000, 0.8) + reeds(k, 1420, 1080, 0.7) + grass_clump(k, 520, 1040, 0.9))
        A(k, "props", k.bush(1880, 1100, 1.0, berries="#ff4a6a"))
        A(k, "mid", k.tree(1700, 850, 0.6, "round") + k.tree(560, 850, 0.45, "round"))
        if not wet(k) and not k.night:
            dragonflies(k, [(1500, 900), (1650, 980)])
    else:
        river(k, "M470 842 C430 900 220 960 -60 1010", "L-60 1090 L520 1090 C600 1000 640 900 610 842",
              flows=("M540 846 C520 930 360 1000 260 1090", "M570 850 C580 930 480 1010 440 1090", "M510 850 C460 910 260 980 80 1070"))
        A(k, "props", watermill(k, 250, 905, 0.7, wheel_side=1))
        A(k, "props", stone_bridge(k, -40, 540, 1090, 140, (0.14, 0.8)))
        A(k, "props", k.tree(1700, 990, 1.25, "round") + k.tree(1890, 900, 0.8, "blossom"))
        A(k, "props", bench(1490, 1000, 0.8, snow))
        if not snow:
            A(k, "props", duck(k, 260, 1060, 0.7, "#ffffff", swim=-80, period=5))
            A(k, "props", reeds(k, 610, 1000, 0.6) + grass_clump(k, 1420, 1060, 1.0))
        A(k, "front", k.bush(1840, 1110, 1.1))
        if not wet(k) and not k.night:
            dragonflies(k, [(300, 860), (480, 940)])
    k.butterflies(2)
    if k.night:
        k.fireflies(16)


# ============================================================================================ WATERFALL
def cliff(k, d, col="#a898b8", top="#6cbf4a"):
    snow = k.weather == "snow"
    dk, lt = mix(col, "#3a2a4a", 0.25), mix(col, "#ffffff", 0.3)
    return (f'<path d="{d}" fill="{col}"/><path d="{d}" fill="{dk}" opacity="0.35" transform="translate(30 20) scale(0.98)"/>'
            f'<path d="{d}" fill="{col}" transform="translate(-10 -6)"/>'), (dk, lt, "#ffffff" if snow else top)


def falls(k, x, y0, y1, w, layer="props"):
    """falling water column with flowing streaks, foam and mist at the bottom"""
    wid = k.id("wf")
    k.defs_add(grad(wid, [(0, "#bfefff"), (0.5, "#7ad4f4"), (1, "#a8e6ff")], vertical=False))
    out = (f'<path d="M{x - w / 2:.0f} {y0} Q{x - w / 2 - 6:.0f} {(y0 + y1) / 2:.0f} {x - w / 2 - 14:.0f} {y1} L{x + w / 2 + 14:.0f} {y1} Q{x + w / 2 + 6:.0f} {(y0 + y1) / 2:.0f} {x + w / 2:.0f} {y0}z" fill="url(#{wid})"/>'
           f'<path d="M{x - w / 2 - 6:.0f} {y0 - 6} Q{x:.0f} {y0 - 22} {x + w / 2 + 6:.0f} {y0 - 6} Q{x:.0f} {y0 + 14} {x - w / 2 - 6:.0f} {y0 - 6}z" fill="#dff8ff"/>')
    for i in range(int(w / 16)):
        sx = x - w / 2 + 10 + i * 16 + (i % 2) * 4
        sid = k.id("ws")
        out += (f'<path id="{sid}" d="M{sx:.0f} {y0} L{sx - 4:.0f} {y1}" stroke="#ffffff" stroke-width="{5 if i % 2 else 3}" stroke-linecap="round" '
                f'stroke-dasharray="{60 + (i % 3) * 30} {40 + (i % 4) * 20}" opacity="{0.75 if i % 2 else 0.5}"/>')
        flow(k, f"#{sid}", 420 + (i % 3) * 60)
    foam = ""
    for i in range(7):
        fid = k.id("fo")
        fx = x - w / 2 - 20 + i * (w + 40) / 6
        foam += f'<circle id="{fid}" cx="{fx:.0f}" cy="{y1 - 6}" r="{22 + (i % 3) * 6}" fill="#ffffff" opacity="0.9"/>'
        yoyo(k, f"#{fid}", {"scale": 1.35, "y": -8, "transformOrigin": "50% 50%"}, 0.35 + (i % 3) * 0.1, (i % 4) * 0.1)
    A(k, layer, out + foam)
    mist = ""
    mids = []
    for i in range(5):
        mid = k.id("mi")
        mids.append(mid)
        mist += f'<circle id="{mid}" cx="{x + (i - 2) * w * 0.35:.0f}" cy="{y1 - 10}" r="30" fill="#ffffff" opacity="0"/>'
    A(k, layer, mist)

    def puff(st, t0, t1):
        for i, mid in enumerate(mids):
            d = 2.2 + i * 0.3
            st.tw(f"#{mid}", {"opacity": 0.55, "y": 0, "scale": 1}, t0, "set")
            st.tw(f"#{mid}", {"opacity": 0, "y": -90, "x": (i - 2) * 30, "scale": 2.4, "transformOrigin": "50% 50%", "duration": d, "repeat": nrep(t0, t1, d), "ease": "power1.out"}, t0 + i * 0.35)
    k.anim(puff)


def pool(k, cx, cy, rx, ry, layer="props"):
    pid = k.id("pl")
    k.defs_add(grad(pid, ["#5ac8ec", "#2f8ec8"]))
    out = (f'<ellipse cx="{cx}" cy="{cy + 8}" rx="{rx + 16}" ry="{ry + 10}" fill="#8a8aa8"/>'
           f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#{pid})"/>')
    A(k, layer, out)
    pts = [(cx + k.rnd.uniform(-0.7, 0.7) * rx, cy + k.rnd.uniform(-0.2, 0.6) * ry, k.rnd.uniform(30, 70)) for _ in range(6)]
    water_lines(k, pts, layer=layer)


def rainbow(k, cx, cy, r, layer="far"):
    if not sunny(k) or k.time == "sunset":
        return
    rid = k.id("rb")
    bands = "".join(f'<path d="M{cx - r + i * 14} {cy} A{r - i * 14} {r - i * 14} 0 0 1 {cx + r - i * 14} {cy}" fill="none" stroke="{c}" stroke-width="15"/>'
                    for i, c in enumerate(("#ff5a5a", "#ffa03a", "#ffe03a", "#5ad05a", "#4aa8ff", "#8a6aff")))
    A(k, layer, f'<g id="{rid}" opacity="0.55">{bands}</g>')
    yoyo(k, f"#{rid}", {"opacity": 0.3}, 2.6)


@bgkit.theme("waterfall", weathers=("clear", "cloudy", "windy", "rain"), arrangements=2)
def waterfall(k):
    k.sky()
    k.far_hills(700, ["#b8e68a", "#a2d878"])
    k.far_trees(790, ("#6abb52", "#58a846"))
    k.ground(850, ("#8ed25e", "#5aa83c"), flowers=True, wave=10)
    rc = "#a898b8"
    if k.arr == 0:
        d = "M-20 1090 L-20 170 Q60 150 140 180 Q220 150 250 200 L360 200 Q420 160 470 230 Q520 300 520 420 Q560 560 540 700 Q600 800 580 900 L560 1090z"
        A(k, "mid", f'<path d="{d}" fill="{mix(rc, "#3a2a4a", 0.3)}" transform="translate(16 10)"/><path d="{d}" fill="{rc}"/>'
                    '<path d="M400 240 Q470 300 480 440 Q500 600 490 760 L560 760 Q600 600 530 420 Q520 300 470 230z" fill="#8a7a9e" opacity="0.6"/>'
                    '<path d="M20 300 Q80 280 120 320 M30 520 Q110 500 160 540 M380 520 Q430 500 470 540 M60 720 Q140 700 200 740" stroke="#c4b8d4" stroke-width="10" fill="none" stroke-linecap="round"/>'
                    '<path d="M-20 190 Q60 150 140 180 Q220 150 250 200 L250 222 Q200 200 140 214 Q60 190 -20 222z" fill="#6cbf4a"/>'
                    '<path d="M360 200 Q420 160 470 230 L456 252 Q410 200 360 222z" fill="#6cbf4a"/>')
        A(k, "mid", k.bush(120, 190, 0.7) + k.bush(440, 220, 0.5, ("#4fae3c", "#5fbf4a", "#78d562")) + k.bush(470, 560, 0.45) + k.bush(60, 640, 0.5)
            + vine(k, 200, 240, y0=200) + vine(k, 420, 200, y0=230) + vine(k, 40, 300, y0=190))
        falls(k, 305, 205, 870, 110, "mid")
        rainbow(k, 420, 900, 300, "mid")
        pool(k, 330, 925, 290, 62, "props")
        fish_jump(k, 360, 940, 0.6, period=3.6, offset=0.8)
        A(k, "props", rock(40, 990, 0.8, "#a9a6c0", moss=True) + rock(590, 970, 0.45, "#b4aac8", moss=True) + rock(120, 1070, 0.6))
        A(k, "props", k.tree(1640, 900, 1.05, "round") + k.tree(1860, 960, 1.2, "round"))
        A(k, "props", fern(k, 1500, 990, 0.8) + fern(k, 640, 1000, 0.55, flip=True) + grass_clump(k, 1440, 1040, 1.0))
        A(k, "props", shrooms(k, 1540, 1060, 0.6))
        dragonflies(k, [(500, 860), (300, 800)])
    else:
        d = "M1940 1090 L1940 130 Q1860 110 1780 150 Q1700 120 1640 160 Q1560 140 1500 200 Q1440 280 1430 420 Q1380 560 1400 700 Q1350 800 1370 900 L1380 1090z"
        A(k, "mid", f'<path d="{d}" fill="{mix(rc, "#3a2a4a", 0.3)}" transform="translate(-16 10)"/><path d="{d}" fill="{rc}"/>'
                    '<path d="M1500 210 Q1450 300 1440 440 Q1420 600 1430 760 L1480 760 Q1470 600 1490 440 Q1500 320 1540 230z" fill="#8a7a9e" opacity="0.6"/>'
                    '<path d="M1500 520 h260 v26 h-260z" fill="#8a7a9e"/><path d="M1500 516 Q1640 500 1780 516 L1780 530 L1500 530z" fill="#6cbf4a"/>'
                    '<path d="M1560 320 Q1640 300 1700 340 M1820 640 Q1880 620 1920 660 M1460 680 Q1520 660 1570 700" stroke="#c4b8d4" stroke-width="10" fill="none" stroke-linecap="round"/>'
                    '<path d="M1940 150 Q1860 110 1780 150 Q1700 120 1640 160 Q1560 140 1500 200 L1510 224 Q1570 166 1640 184 Q1700 146 1780 176 Q1860 140 1940 176z" fill="#6cbf4a"/>')
        A(k, "mid", k.bush(1840, 170, 0.6) + k.bush(1560, 200, 0.5, ("#4fae3c", "#5fbf4a", "#78d562")) + k.bush(1460, 700, 0.45)
            + vine(k, 1720, 260, y0=160) + vine(k, 1520, 200, y0=210) + vine(k, 1900, 220, y0=150))
        falls(k, 1640, 175, 530, 90, "mid")
        falls(k, 1600, 535, 880, 120, "mid")
        falls(k, 1850, 300, 880, 60, "mid")
        rainbow(k, 1560, 900, 280, "mid")
        pool(k, 1660, 935, 300, 64, "props")
        fish_jump(k, 1560, 950, 0.6, period=4.2, offset=1.6, dir_=-1)
        A(k, "props", rock(1380, 980, 0.6, "#b4aac8", moss=True) + rock(1900, 1000, 0.7, "#a9a6c0", moss=True))
        A(k, "props", k.tree(200, 960, 1.3, "round") + k.tree(450, 880, 0.7, "round"))
        A(k, "props", hollow_log(380, 1060, 0.6) + fern(k, 90, 1070, 0.9) + shrooms(k, 560, 1030, 0.6))
        lily = '<g transform="translate(1480 990)"><ellipse rx="40" ry="13" fill="#3aa83a"/><ellipse cx="-4" cy="-3" rx="28" ry="8" fill="#5ac84a"/></g>'
        A(k, "props", lily)
        dragonflies(k, [(1450, 860), (1700, 820)])
    k.butterflies(2)
    if k.night:
        k.fireflies(18)


# ============================================================================================ FLOWER FIELD
def tulip(x, y, s, col):
    dk = mix(col, "#000000", 0.18)
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M0 0 v-30" stroke="#4a9a3a" stroke-width="4"/>'
            f'<path d="M-12 -40 Q-14 -60 -6 -62 L0 -52 L6 -62 Q14 -60 12 -40 Q0 -28 -12 -40z" fill="{col}"/><path d="M0 -52 L6 -62 Q14 -60 12 -40 Q6 -34 0 -34z" fill="{dk}" opacity="0.4"/></g>')


def tulip_rows(k, vp=(960, 770), y0=846, cols=("#ff4a5a", "#ffd23a", "#ff7ac8", "#ff8a2a", "#b06aff", "#ffffff")):
    """perspective rows of tulips running to a vanishing point near the horizon"""
    snow = k.weather == "snow"
    cid = k.id("tc")
    k.defs_add(f'<clipPath id="{cid}"><path d="{wave_path(y0, 6, 6, phase=0.4)}"/></clipPath>')
    vx, vy = vp
    out = ""
    flowers = ""
    n = 34
    x0, x1 = -1700, 3620
    xs = [x0 + i * (x1 - x0) / n for i in range(n + 1)]
    for i in range(n):
        xa, xb = xs[i], xs[i + 1]
        if i % 2 == 0 or snow:
            out += f'<path d="M{vx} {vy} L{xa:.0f} 1080 L{xb:.0f} 1080z" fill="{"#6cbf48" if not snow else "#f2f6fc"}"/>'
            continue
        c = cols[(i // 2) % len(cols)]
        out += f'<path d="M{vx} {vy} L{xa:.0f} 1080 L{xb:.0f} 1080z" fill="{mix(c, "#3f9a32", 0.35)}"/>'
        for j in range(16):
            f = (j + 0.5) / 16
            yy = y0 + (1095 - y0) * f ** 1.3
            t = (yy - vy) / (1080 - vy)
            if not -200 < vx + ((xa + xb) / 2 - vx) * t < 2120:
                continue
            for q in (0.2, 0.5, 0.8):
                xx = vx + ((xa * (1 - q) + xb * q) - vx) * t
                flowers += tulip(xx, yy + 6, 0.2 + 0.9 * t, c)
    A(k, "ground", f'<g clip-path="url(#{cid})">{out}{flowers if not snow else ""}</g>')


def sunflower(k, x, y, s=1.0, h=380, lean=0):
    hid = k.id("sf")
    leaves = (f'<path d="M0 {-h * 0.35:.0f} Q-60 {-h * 0.45:.0f} -80 {-h * 0.32:.0f} Q-40 {-h * 0.28:.0f} 0 {-h * 0.3:.0f}z" fill="#4fae3c"/>'
              f'<path d="M0 {-h * 0.6:.0f} Q60 {-h * 0.7:.0f} 84 {-h * 0.56:.0f} Q40 {-h * 0.52:.0f} 0 {-h * 0.55:.0f}z" fill="#5fbf4a"/>')
    petals = "".join(f'<ellipse cx="0" cy="-50" rx="16" ry="34" fill="{"#ffd23a" if i % 2 else "#ffc21a"}" transform="rotate({i * 24})"/>' for i in range(15))
    head = (f'<g id="{hid}">{petals}<circle r="34" fill="#8a5a24"/><circle r="24" fill="#6a4218"/>'
            + "".join(f'<circle cx="{14 * math.cos(a):.0f}" cy="{14 * math.sin(a):.0f}" r="3" fill="#a87436"/>' for a in (0, 1.2, 2.4, 3.6, 4.8))
            + '<circle cx="-8" cy="-6" r="4" fill="#2a1a10"/><circle cx="8" cy="-6" r="4" fill="#2a1a10"/><path d="M-10 6 Q0 16 10 6" stroke="#2a1a10" stroke-width="3" fill="none" stroke-linecap="round"/></g>')
    sid = k.id("ss")
    swing(k, sid, 2.5, "0 0", 2.2 + k.rnd.uniform(0, 0.8))
    inner = (f'<g id="{sid}"><path d="M0 0 Q{lean * 0.5 + 10:.0f} {-h * 0.5:.0f} {lean} {-h}" stroke="#4a9a3a" stroke-width="12" fill="none" stroke-linecap="round"/>{leaves}'
             f'<g transform="translate({lean} {-h})">{head}</g></g>')
    return G(x, y, s, inner)


def skep(k, x, y, s=1.0):
    """straw bee skep on a little wooden stand"""
    inner = ('<rect x="-70" y="-70" width="140" height="16" rx="6" fill="#a86a34"/><path d="M-56 -54 v54 M56 -54 v54" stroke="#8a5a2a" stroke-width="12" stroke-linecap="round"/>'
             '<path d="M-60 -70 Q-70 -200 0 -210 Q70 -200 60 -70z" fill="#f2c25a"/>'
             + "".join(f'<path d="M{-64 + i * 3} {-90 - i * 26} Q0 {-100 - i * 26} {64 - i * 3} {-90 - i * 26}" stroke="#d8a03a" stroke-width="6" fill="none"/>' for i in range(5))
             + '<ellipse cx="0" cy="-86" rx="16" ry="12" fill="#5a3a1a"/>')
    return G(x, y, s, inner)


def hot_air_balloon(k, x, y, s=1.0, cols=("#ff5a5a", "#ffd23a", "#4ab8ff")):
    bid = k.id("ha")
    a, b, c = cols
    stripes = (f'<path d="M0 -150 Q-120 -150 -120 -40 Q-120 40 -40 100 L40 100 Q120 40 120 -40 Q120 -150 0 -150z" fill="{a}"/>'
               f'<path d="M0 -150 Q-60 -150 -62 -40 Q-60 40 -20 100 L20 100 Q60 40 62 -40 Q60 -150 0 -150z" fill="{b}"/>'
               f'<path d="M0 -150 Q-20 -150 -20 -40 Q-18 40 -6 100 L6 100 Q18 40 20 -40 Q20 -150 0 -150z" fill="{c}"/>'
               f'<path d="M-70 -120 Q-100 -60 -90 0" stroke="#fff" stroke-width="10" fill="none" opacity="0.35" stroke-linecap="round"/>'
               f'<path d="M-36 102 L-22 150 M36 102 L22 150" stroke="#8a5a34" stroke-width="4"/><rect x="-26" y="148" width="52" height="40" rx="6" fill="#b07444"/>'
               f'<rect x="-26" y="148" width="52" height="10" fill="#8a5a34"/>')
    yoyo(k, f"#{bid}", {"y": -24}, 2.6 + k.rnd.uniform(0, 1), k.rnd.uniform(0, 1))
    did = k.id("hd")
    k.anim(lambda st, t0, t1: st.tw(f"#{did}", {"x": 28 * (t1 - t0), "duration": t1 - t0, "ease": "none"}, t0))
    return G(x, y, s, f'<g id="{did}"><g id="{bid}">{stripes}</g></g>')


def lavender_rows(k, ys=(872, 905, 945, 995, 1060), col="#9a6ae0"):
    snow = k.weather == "snow"
    out = ""
    for i, yy in enumerate(ys):
        w = 14 + i * 9
        c = mix(col, "#ffffff", 0.18 * (i % 2))
        if snow:
            c = "#f2f6fc"
        d = f"M-40 {yy} Q480 {yy - 24 - i * 4} 960 {yy - 6} Q1440 {yy + 14} 1960 {yy - 16}"
        out += (f'<path d="{d}" stroke="{"#5a9a4a" if not snow else "#dfe8f4"}" stroke-width="{w * 0.9:.0f}" fill="none" transform="translate(0 {w * 0.35:.0f})"/>'
                f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-dasharray="0.1 {w * 1.3:.0f}"/>'
                f'<path d="{d}" stroke="{mix(c, "#ffffff", 0.35)}" stroke-width="{w * 0.45:.0f}" fill="none" stroke-linecap="round" stroke-dasharray="0.1 {w * 1.3:.0f}" transform="translate({-w * 0.1:.0f} {-w * 0.25:.0f})"/>')
    A(k, "ground", out)


def daisy_clump(k, x, y, s=1.0, col="#ffffff"):
    gid = k.id("dc")
    inner = ""
    for i, (dx, h) in enumerate(((-40, 120), (0, 170), (40, 140), (-10, 90))):
        petals = "".join(f'<ellipse cx="0" cy="-16" rx="7" ry="15" fill="{col}" transform="rotate({j * 30})"/>' for j in range(12))
        inner += (f'<path d="M{dx} 0 Q{dx + 8} {-h * 0.5} {dx} {-h}" stroke="#4a9a3a" stroke-width="6" fill="none"/>'
                  f'<path d="M{dx} {-h * 0.4:.0f} q-30 -10 -40 6 q20 6 40 -6z" fill="#5fbf4a"/>'
                  f'<g transform="translate({dx} {-h})">{petals}<circle r="10" fill="#ffc21a"/></g>')
    swing(k, gid, 3, "0 0", 1.9 + k.rnd.uniform(0, 0.6))
    return G(x, y, s, inner, gid)


def cottage_far(k, x, y, s):
    win = "#ffd86a" if k.night else "#bfe6ff"
    inner = (f'<rect x="-90" y="-120" width="180" height="120" fill="#fff2dc"/><path d="M-110 -110 L0 -190 L110 -110z" fill="#e8574f"/>'
             f'<rect x="-60" y="-90" width="36" height="36" fill="{win}"/><rect x="24" y="-90" width="36" height="36" fill="{win}"/><rect x="-14" y="-60" width="28" height="60" fill="#a0603a"/>')
    if k.night:
        A(k, "lights", G(x, y, s, f'<rect x="-60" y="-90" width="36" height="36" fill="#ffd86a"/><rect x="24" y="-90" width="36" height="36" fill="#ffd86a"/>') + glow(k, x, y - 70 * s, 90 * s, "#ffd86a", 0.3))
    return G(x, y, s, inner)


@bgkit.theme("flower_field", weathers=("clear", "cloudy", "windy", "rain"), arrangements=2)
def flower_field(k):
    k.sky()
    if k.arr == 0:
        k.far_hills(690, ["#b8e68a", "#a2d878"])
        A(k, "far", cottage_far(k, 1480, 700, 0.5))
        A(k, "far", k.tree(1600, 712, 0.3, "round") + k.tree(1370, 716, 0.24, "round"))
        k.ground(846, ("#8fdc5e", "#5fb63e"), tufts=False, flowers=False, wave=6)
        tulip_rows(k)
        for i, (x, h, lean) in enumerate(((70, 470, 10), (210, 400, -14), (340, 330, 12), (450, 260, -8))):
            A(k, "props", sunflower(k, x, 1080 - i * 22, 1.0, h, lean))
        A(k, "props", skep(k, 1620, 1000, 0.9) + k.bush(1820, 1020, 0.9, ("#4fae3c", "#5fbf4a", "#78d562"), berries="#ff6f91"))
        A(k, "props", lantern(k, 1680, 937, 0.8))
        bees(k, 1600, 830, 4, 160, 70)
        bees(k, 300, 700, 2, 140, 60)
        falling(k, 8, ("#ff7ac8", "#ffd23a", "#ff4a5a"), kind="petal", speed=(8, 12), size=0.9)
    else:
        A(k, "far", f'<path d="{wave_path(660, 50, 3, phase=4.2)}" fill="#b8e68a"/><path d="{wave_path(740, 40, 4, phase=1.1)}" fill="#a6dc7a"/>')
        A(k, "far", f'<path d="M1300 820 Q1560 640 1920 700 L1920 900 L1300 900z" fill="#9ad070"/>')
        k.ground(850, ("#8fd860", "#5fb63e"), tufts=False, flowers=False, wave=8)
        lavender_rows(k)
        A(k, "mid", k.tree(1640, 700, 0.9, "round"))
        swing_id = k.id("sw")
        A(k, "mid", f'<g transform="translate(1720 600)"><g id="{swing_id}"><path d="M-24 0 L-24 120 M24 0 L24 120" stroke="#8a6a4a" stroke-width="4"/>'
                    f'<rect x="-36" y="116" width="72" height="12" rx="5" fill="#ff6f6f"/></g></g>')
        k.anim(lambda st, t0, t1: st.tw(f"#{swing_id}", {"rotation": 12, "svgOrigin": "0 0", "duration": 1.4, "yoyo": True, "repeat": nrep(t0, t1, 1.4), "ease": "sine.inOut"}, t0))
        if not k.night and k.weather != "rain":
            A(k, "sky", hot_air_balloon(k, 520, 300, 0.9) + hot_air_balloon(k, 1120, 200, 0.55, ("#7a6aff", "#ffffff", "#ff7ac8")))
        A(k, "props", daisy_clump(k, 120, 1080, 1.1) + daisy_clump(k, 300, 1070, 0.8, "#ffe0f0") + daisy_clump(k, 1820, 1080, 1.0) + daisy_clump(k, 1640, 1075, 0.75, "#fff4b0"))
        A(k, "props", lantern(k, 1560, 912, 0.8))
        bees(k, 420, 860, 3, 140, 50)
        bees(k, 1500, 860, 2, 120, 50)
        falling(k, 7, ("#c8a8ff", "#ffffff", "#ffd0f0"), kind="petal", speed=(8, 12), size=0.8)
    k.butterflies(4)
    if k.night:
        k.fireflies(20)


# ============================================================================================ PUMPKIN PATCH
def corn(k, x, y, s=1.0, n=5):
    out = ""
    for i in range(n):
        gid = k.id("co")
        dx = i * 60
        h = 340 + (i % 3) * 30
        leaves = "".join(f'<path d="M0 {-h * f:.0f} Q{side * 50} {-h * f - 40:.0f} {side * 90} {-h * f + 10:.0f} Q{side * 40} {-h * f - 10:.0f} 0 {-h * f + 14:.0f}z" fill="{c}"/>'
                         for f, side, c in ((0.3, -1, "#c8b048"), (0.45, 1, "#b8a040"), (0.6, -1, "#d8c058"), (0.75, 1, "#c8b048")))
        ear = f'<ellipse cx="10" cy="{-h * 0.55:.0f}" rx="12" ry="30" fill="#ffd23a" transform="rotate(20 10 {-h * 0.55:.0f})"/><path d="M4 {-h * 0.55 + 4:.0f} q16 -30 6 -42" stroke="#a8b040" stroke-width="8" fill="none"/>'
        tassel = f'<path d="M0 {-h} l-10 -30 M0 {-h} l10 -34 M0 {-h} l0 -36" stroke="#e8c060" stroke-width="4" stroke-linecap="round"/>'
        out += G(x + dx * s, y + (i % 2) * 14 * s, s, f'<path d="M-6 0 L-4 {-h} L4 {-h} L6 0z" fill="#b8a040"/>{leaves}{ear}{tassel}', gid)
        swing(k, gid, 2.2, "0 0", 2.0 + (i % 3) * 0.3)
    return out


def scarecrow(k, x, y, s=1.0):
    aid = k.id("sca")
    inner = (f'<rect x="-8" y="-380" width="16" height="380" fill="#8a5a34"/>'
             f'<g id="{aid}"><rect x="-150" y="-300" width="300" height="14" rx="6" fill="#8a5a34"/>'
             f'<path d="M-140 -306 L-60 -306 L-60 -270 L-130 -270z" fill="#4a8ad8"/><path d="M140 -306 L60 -306 L60 -270 L130 -270z" fill="#4a8ad8"/>'
             f'<path d="M-150 -290 l-20 10 l18 4 l-14 14 l20 -8z M150 -290 l20 10 l-18 4 l14 14 l-20 -8z" fill="#f2c25a"/></g>'
             f'<path d="M-62 -310 L62 -310 L70 -150 L-70 -150z" fill="#4a8ad8"/><path d="M-62 -310 L62 -310 L54 -280 L-54 -280z" fill="#3a74c0"/>'
             f'<rect x="-30" y="-250" width="34" height="34" fill="#ff6a5a"/><path d="M-70 -150 L70 -150 L60 -100 L-60 -100z" fill="#a86a34"/>'
             f'<path d="M-50 -100 l-10 24 l16 -6 l4 16 l10 -22z M40 -100 l10 26 l-16 -8 l-6 16 l-6 -22z" fill="#f2c25a"/>'
             f'<circle cx="0" cy="-350" r="44" fill="#f2d8a0"/><circle cx="-15" cy="-356" r="6" fill="#3a2a1a"/><circle cx="15" cy="-356" r="6" fill="#3a2a1a"/>'
             f'<path d="M-16 -334 Q0 -322 16 -334" stroke="#3a2a1a" stroke-width="4" fill="none" stroke-linecap="round"/><ellipse cx="-24" cy="-340" rx="8" ry="5" fill="#ff9a8a" opacity="0.7"/><ellipse cx="24" cy="-340" rx="8" ry="5" fill="#ff9a8a" opacity="0.7"/>'
             f'<path d="M-80 -376 Q0 -392 80 -376 Q60 -366 0 -368 Q-60 -366 -80 -376z" fill="#c89a4a"/><path d="M-44 -380 Q-40 -440 0 -444 Q40 -440 44 -380z" fill="#d8aa5a"/>'
             f'<rect x="-44" y="-396" width="88" height="14" fill="#ff6a5a"/>')
    swing(k, aid, 2.5, "0 -300", 1.8)
    hid = k.id("scb")
    swing(k, hid, 1.5, "0 0", 2.2)
    return G(x, y, s, f'<g id="{hid}">{inner}</g>')


def crow(k, x, y, s=1.0, fly=False):
    """friendly crow that pecks / hops; fly=True flies off and comes back"""
    cid, hid, wid = k.id("cw"), k.id("ch"), k.id("cww")
    col = "#3a3450"
    inner = (f'<path d="M-24 -18 L-56 -6 L-50 -22z" fill="{col}"/><ellipse cx="0" cy="-24" rx="28" ry="20" fill="{col}"/>'
             f'<g id="{wid}"><path d="M-14 -30 Q0 -44 20 -26 Q4 -20 -14 -30z" fill="#4a4466"/></g>'
             f'<g id="{hid}"><circle cx="22" cy="-44" r="15" fill="{col}"/><path d="M34 -48 l20 6 l-20 6z" fill="#ffb02a"/><circle cx="26" cy="-48" r="5" fill="#fff"/><circle cx="27" cy="-48" r="2.5" fill="#1a1a1a"/></g>'
             f'<path d="M-4 -4 v4 M8 -4 v4" stroke="#ffb02a" stroke-width="4"/>')

    def act(st, t):
        st.tw(f"#{hid}", {"rotation": 30, "svgOrigin": "14 -36", "duration": 0.15, "yoyo": True, "repeat": 3}, t)
        st.tw(f"#{cid}", {"y": -14, "duration": 0.15, "yoyo": True, "repeat": 1, "ease": "power1.out"}, t + 1.0)
        st.tw(f"#{wid}", {"rotation": -40, "svgOrigin": "-10 -30", "duration": 0.12, "yoyo": True, "repeat": 3}, t + 1.0)
    every(k, 2.8, k.rnd.uniform(0.2, 1.2), act)
    return G(x, y, s, inner, cid)


def wagon(k, x, y, s=1.0):
    inner = (f'<path d="M150 -60 L250 -20" stroke="#8a5a34" stroke-width="10" stroke-linecap="round"/>'
             + pumpkin(-90, -100, 0.6) + pumpkin(-10, -110, 0.75, "#ffa02a") + pumpkin(80, -100, 0.6, "#ff7a1a") + pumpkin(-40, -150, 0.5, "#ff9a2a") + pumpkin(40, -150, 0.45)
             + '<rect x="-160" y="-120" width="320" height="80" rx="8" fill="#c8524a"/><rect x="-160" y="-120" width="320" height="16" rx="6" fill="#e8745a"/>'
             '<path d="M-110 -120 v80 M-40 -120 v80 M40 -120 v80 M110 -120 v80" stroke="#a83a34" stroke-width="6"/>'
             '<circle cx="-100" cy="-30" r="34" fill="#5a4a5a"/><circle cx="-100" cy="-30" r="14" fill="#c8c0d0"/><circle cx="100" cy="-30" r="34" fill="#5a4a5a"/><circle cx="100" cy="-30" r="14" fill="#c8c0d0"/>')
    return G(x, y, s, inner)


def hay(x, y, s=1.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-80" y="-90" width="160" height="90" rx="18" fill="#f2c84a"/>'
            f'<rect x="-80" y="-90" width="160" height="20" rx="10" fill="#f8d870"/><path d="M-50 -90 v90 M50 -90 v90" stroke="#c8962a" stroke-width="6"/>'
            + "".join(f'<path d="M{dx} -70 q6 20 0 40" fill="none" stroke="#d8a832" stroke-width="3"/>' for dx in (-30, -10, 14, 30)) + '</g>')


def jack(k, x, y, s=1.0, col="#ff8a1a"):
    """carved pumpkin: friendly face, lit at night"""
    lit = k.night or k.time == "sunset"
    svg = pumpkin(x, y, s, col, face=True, lit=lit)
    if lit:
        fid = k.id("jk")
        face = (f'<path d="M-36 -60 L-20 -80 L-6 -60z M6 -60 L20 -80 L36 -60z" fill="#ffe27a"/>'
                f'<path d="M-40 -34 Q0 0 40 -34 Q30 -30 22 -24 L16 -34 L6 -22 L-6 -22 L-16 -34 L-22 -24 Q-30 -30 -40 -34z" fill="#ffe27a"/>')
        A(k, "lights", glow(k, x, y - 46 * s, 160 * s, "#ffb43a", 0.45, flicker=True) + G(x, y, s, face, fid))
        yoyo(k, f"#{fid}", {"opacity": 0.75}, 0.22 + k.rnd.uniform(0, 0.1))
    return svg


def patch_rows(k, rows, avoid=(560, 1360)):
    """furrows with vines + pumpkins; rows: [(y, scale)]"""
    snow = k.weather == "snow"
    out = ""
    pk = ""
    for (yy, sc) in rows:
        out += f'<path d="M-40 {yy} Q960 {yy - 14} 1960 {yy}" stroke="{"#a87a48" if not snow else "#e6ecf6"}" stroke-width="{26 * sc:.0f}" fill="none" stroke-linecap="round"/>'
        if snow:
            continue
        out += f'<path d="M-40 {yy - 4} Q200 {yy - 20} 400 {yy - 4} T 800 {yy - 4} T 1200 {yy - 4} T 1600 {yy - 4} T 2000 {yy - 4}" stroke="#5a9a3a" stroke-width="{5 * sc:.1f}" fill="none"/>'
        for xx in range(0, 1960, int(90 * sc + 40)):
            out += f'<ellipse cx="{xx + 20}" cy="{yy - 14 * sc:.0f}" rx="{24 * sc:.0f}" ry="{12 * sc:.0f}" fill="{"#5fae3c" if (xx // 90) % 2 else "#4a9a32"}"/>'
        x = k.rnd.uniform(20, 140)
        while x < 1920:
            if not (avoid[0] < x < avoid[1]) or sc < 0.5:
                c = k.rnd.choice(("#ff8a1a", "#ffa02a", "#ff7a1a", "#ffb43a"))
                pk += pumpkin(x, yy + 6 * sc, sc * k.rnd.uniform(0.55, 0.85), c)
            x += k.rnd.uniform(200, 340) * sc
    A(k, "ground", out + pk)


def farm_stand(k, x, y, s=1.0):
    snow = k.weather == "snow"
    aw = "".join(f'<path d="M{-170 + i * 40} -300 L{-130 + i * 40} -300 L{-130 + i * 40} -250 Q{-150 + i * 40} -236 {-170 + i * 40} -250z" fill="{"#ff5a4a" if i % 2 == 0 else "#ffffff"}"/>' for i in range(9))
    inner = (f'<path d="M-160 0 L-160 -300 M160 0 L160 -300" stroke="#8a5a34" stroke-width="16"/>{aw}'
             f'<rect x="-180" y="-316" width="370" height="18" rx="6" fill="{"#c83a3a" if not snow else "#ffffff"}"/>'
             f'<rect x="-170" y="-130" width="340" height="130" fill="#c8884a"/><rect x="-170" y="-130" width="340" height="18" fill="#a86a34"/>'
             + "".join(f'<path d="M{-170 + i * 68} -112 v112" stroke="#a86a34" stroke-width="5"/>' for i in range(1, 5))
             + pumpkin(-110, -130, 0.5) + pumpkin(-40, -130, 0.62, "#ffa02a") + pumpkin(40, -130, 0.5, "#ffd23a") + pumpkin(110, -130, 0.58, "#ff7a1a")
             + '<rect x="-60" y="-220" width="120" height="56" rx="8" fill="#fff4dc"/>' + pumpkin(0, -170, 0.35))
    out = G(x, y, s, inner)
    # string of bulbs under the awning
    bulbs = ""
    for i in range(9):
        bx = x + (-160 + i * 40) * s
        by = y + (-236 + 10 * math.sin(i / 8 * math.pi)) * s
        c = ("#ffd23a", "#ff6a5a", "#7ad0ff", "#8aff8a")[i % 4]
        bulbs += f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="{7 * s:.0f}" fill="{c if (k.night or k.time == "sunset") else "#f4f4f4"}"/>'
    out += bulbs
    if k.night or k.time == "sunset":
        bid = k.id("bu")
        A(k, "lights", f'<g id="{bid}">{bulbs}</g>' + "".join(glow(k, x + (-160 + i * 40) * s, y - 230 * s, 34 * s, "#ffe28a", 0.5) for i in range(0, 9, 2)))
        yoyo(k, f"#{bid}", {"opacity": 0.6}, 0.6)
    return out


def barn_far(k, x, y, s=1.0):
    win = "#ffd86a" if k.night else "#fff3d8"
    snow = k.weather == "snow"
    inner = (f'<path d="M-200 0 L-200 -230 L-120 -330 L120 -330 L200 -230 L200 0z" fill="#d8423a"/>'
             f'<path d="M-232 -214 L-130 -360 L130 -360 L232 -214 L208 -214 L120 -336 L-120 -336 L-208 -214z" fill="{"#5a4a5a" if not snow else "#ffffff"}"/>'
             f'<rect x="-80" y="-170" width="160" height="170" fill="#a82e28"/><path d="M-80 -170 L80 0 M80 -170 L-80 0" stroke="#fff" stroke-width="8"/>'
             f'<rect x="-80" y="-170" width="160" height="170" fill="none" stroke="#fff" stroke-width="10"/><rect x="-40" y="-290" width="80" height="60" rx="6" fill="{win}" stroke="#fff" stroke-width="8"/>')
    if k.night:
        A(k, "lights", G(x, y, s, '<rect x="-40" y="-290" width="80" height="60" rx="6" fill="#ffd86a"/>') + glow(k, x, y - 260 * s, 100 * s, "#ffd86a", 0.3))
    return G(x, y, s, inner)


@bgkit.theme("pumpkin_patch", weathers=("clear", "cloudy", "windy", "rain"), arrangements=2)
def pumpkin_patch(k):
    k.sky()
    haze = "#ffe8c8" if k.time != "night" else "#8a90c0"
    A(k, "far", f'<path d="{wave_path(690, 36, 4, phase=0.9)}" fill="{mix("#d8c070", haze, 0.3)}"/>')
    A(k, "far", far_blobs(k, 780, [mix(c, haze, 0.35) for c in ("#f0a050", "#e87a40", "#f4c050", "#c8b050")], (40, 70)))
    k.ground(840, ("#c8c068", "#a09848"), flowers=False, wave=8)
    if k.arr == 0:
        A(k, "far", barn_far(k, 1180, 790, 0.32))
        patch_rows(k, [(880, 0.45), (935, 0.65), (1000, 0.85), (1075, 1.05)])
        A(k, "mid", corn(k, 1470, 870, 0.9, 8))
        A(k, "props", scarecrow(k, 320, 980, 1.0))
        A(k, "props", crow(k, 320 + 120, 980 - 306, 0.8))
        A(k, "props", wagon(k, 1640, 1010, 0.95))
        A(k, "props", jack(k, 1440, 1050, 0.7) + jack(k, 130, 1060, 0.8, "#ffa02a"))
        A(k, "props", hay(520, 1050, 0.7))
        A(k, "props", k.tree(90, 880, 0.8, "autumn"))
    else:
        A(k, "far", barn_far(k, 520, 790, 0.38) + k.tree(700, 790, 0.35, "autumn", AUT[1]))
        patch_rows(k, [(880, 0.45), (935, 0.65), (1000, 0.85), (1075, 1.05)])
        A(k, "mid", rail_fence(862, 1200, 1940, step=180))
        A(k, "props", crow(k, 1380 + 180 * 2, 862 - 120, 0.7))
        A(k, "props", hay(140, 1000, 1.0) + hay(310, 1000, 1.0) + hay(225, 912, 1.0))
        A(k, "props", jack(k, 190, 822, 0.7) + pumpkin(270, 822, 0.5, "#ffb43a"))
        A(k, "props", farm_stand(k, 1640, 990, 0.95))
        A(k, "mid", k.tree(1890, 880, 0.95, "autumn", AUT[1]))
        A(k, "props", jack(k, 470, 1050, 0.75) + jack(k, 1430, 1060, 0.6, "#ffa02a"))
    falling(k, 10, ("#ff9a3a", "#e8642a", "#ffc23a", "#c8302a"), speed=(6, 10))
    k.butterflies(2, ("#ffb43a", "#ff7a3a", "#ffffff"))
    if k.night:
        k.fireflies(10)


# ============================================================================================ ORCHARD
def orchard_rows(k, y, n, s, step, col="apple"):
    out = ""
    x = -60 + (step / 2 if n % 2 else 0)
    while x < 1990:
        out += k.tree(x, y, s, col)
        x += step
    return out


def ladder(x0, y0, x1, y1, w=50):
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    out = (f'<path d="M{x0 + nx:.0f} {y0 + ny:.0f} L{x1 + nx:.0f} {y1 + ny:.0f} M{x0 - nx:.0f} {y0 - ny:.0f} L{x1 - nx:.0f} {y1 - ny:.0f}" stroke="#c8884a" stroke-width="12" stroke-linecap="round"/>')
    for i in range(1, 8):
        f = i / 8
        cx, cy = x0 + dx * f, y0 + dy * f
        out += f'<path d="M{cx + nx:.0f} {cy + ny:.0f} L{cx - nx:.0f} {cy - ny:.0f}" stroke="#a86a34" stroke-width="8" stroke-linecap="round"/>'
    return out


def basket(x, y, s=1.0, fruit="#ff4a4a"):
    inner = ("".join(f'<circle cx="{-44 + i * 22 + (j % 2) * 11}" cy="{-62 - j * 16}" r="14" fill="{fruit if (i + j) % 4 else "#ffd23a"}"/>' for j in range(2) for i in range(5 - j))
             + '<path d="M-70 -64 L70 -64 L56 0 L-56 0z" fill="#c8884a"/>'
             + "".join(f'<path d="M-66 {-50 + i * 14} L66 {-50 + i * 14}" stroke="#a86a34" stroke-width="4"/>' for i in range(4))
             + '<path d="M-50 -64 Q0 -130 50 -64" stroke="#a86a34" stroke-width="8" fill="none"/>')
    return G(x, y, s, inner)


def crate(x, y, s=1.0, fruit="#ff4a4a"):
    inner = ("".join(f'<circle cx="{-60 + i * 24}" cy="-84" r="14" fill="{fruit if i % 3 else "#7ad04a"}"/>' for i in range(6))
             + '<rect x="-80" y="-84" width="160" height="84" rx="6" fill="#d8a060"/><path d="M-80 -56 h160 M-80 -28 h160" stroke="#b07a40" stroke-width="5"/>'
             '<rect x="-80" y="-84" width="16" height="84" fill="#b07a40"/><rect x="64" y="-84" width="16" height="84" fill="#b07a40"/>')
    return G(x, y, s, inner)


def apple_drop(k, x0, y0, y1, period=4.0, offset=1.0):
    aid = k.id("ad")
    A(k, "props", f'<g transform="translate({x0} {y0})"><g id="{aid}" opacity="0"><circle r="15" fill="#ff4a4a"/><circle cx="-4" cy="-5" r="4" fill="#fff" opacity="0.6"/>'
                  f'<path d="M0 -14 q2 -8 6 -10" stroke="#6a4226" stroke-width="3" fill="none"/></g></g>')
    h = y1 - y0

    def drop(st, t):
        st.tw(f"#{aid}", {"x": 0, "y": 0, "rotation": 0, "opacity": 1}, t, "set")
        st.tw(f"#{aid}", {"y": h, "duration": 0.6, "ease": "power2.in"}, t + 0.4)
        st.tw(f"#{aid}", {"y": h - 40, "x": 20, "rotation": 90, "svgOrigin": "0 0", "duration": 0.22, "ease": "power1.out"}, t + 1.0)
        st.tw(f"#{aid}", {"y": h, "x": 40, "rotation": 180, "svgOrigin": "0 0", "duration": 0.22, "ease": "power1.in"}, t + 1.22)
        st.tw(f"#{aid}", {"x": 70, "rotation": 260, "svgOrigin": "0 0", "duration": 0.6, "ease": "power1.out"}, t + 1.44)
        st.tw(f"#{aid}", {"opacity": 0, "duration": 0.4}, t + period - 0.5)
    every(k, period, offset, drop)


def paper_lanterns(k, x0, x1, y, sag=70, n=7, cols=("#ff6a6a", "#ffd23a", "#7ad0ff", "#ff9ad8", "#8ae08a")):
    on = k.night or k.time == "sunset"
    mx = (x0 + x1) / 2
    out = f'<path d="M{x0} {y} Q{mx} {y + sag * 2} {x1} {y}" stroke="#5a4a4a" stroke-width="3" fill="none"/>'
    lights = ""
    for i in range(n):
        t = (i + 1) / (n + 1)
        px = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1
        py = (1 - t) ** 2 * y + 2 * (1 - t) * t * (y + sag * 2) + t * t * y
        lid = k.id("pl")
        c = cols[i % len(cols)]
        lan = (f'<path d="M0 0 v10" stroke="#5a4a4a" stroke-width="3"/><ellipse cx="0" cy="34" rx="22" ry="26" fill="{c}"/>'
               f'<path d="M-22 34 h44 M-18 22 h36 M-18 46 h36" stroke="{mix(c, "#000000", 0.15)}" stroke-width="2"/>'
               f'<rect x="-10" y="6" width="20" height="6" rx="2" fill="#5a4a4a"/><rect x="-10" y="58" width="20" height="6" rx="2" fill="#5a4a4a"/>')
        out += G(px, py, 1.0, lan, lid)
        swing(k, lid, 6, "0 0", 1.6 + (i % 3) * 0.3)
        if on:
            lights += glow(k, px, py + 34, 70, c, 0.5) + f'<ellipse cx="{px:.0f}" cy="{py + 34:.0f}" rx="18" ry="22" fill="{mix(c, "#ffffff", 0.5)}" opacity="0.7"/>'
    if lights:
        A(k, "lights", lights)
    return out


def bird_house(k, x, y, s=1.0):
    bid = k.id("bh")
    inner = (f'<rect x="-8" y="-260" width="16" height="260" fill="#8a5a34"/><rect x="-50" y="-360" width="100" height="100" rx="6" fill="#7ad0ff"/>'
             f'<path d="M-66 -350 L0 -410 L66 -350z" fill="#ff6a5a"/><circle cx="0" cy="-318" r="18" fill="#3a3040"/>'
             f'<g id="{bid}"><circle cx="0" cy="-318" r="13" fill="#ffd23a"/><circle cx="-4" cy="-322" r="3" fill="#222"/><path d="M8 -318 l10 3 l-10 3z" fill="#ff8a1a"/></g>'
             f'<rect x="-22" y="-290" width="44" height="6" rx="3" fill="#8a5a34"/>')

    def peek(st, t):
        st.tw(f"#{bid}", {"scale": 0.2, "svgOrigin": "0 -318"}, t, "set")
        st.tw(f"#{bid}", {"scale": 1, "svgOrigin": "0 -318", "duration": 0.3, "ease": "back.out"}, t + 0.2)
        st.tw(f"#{bid}", {"rotation": 20, "svgOrigin": "0 -318", "duration": 0.2, "yoyo": True, "repeat": 3}, t + 0.6)
        st.tw(f"#{bid}", {"scale": 0.2, "svgOrigin": "0 -318", "duration": 0.25}, t + 2.2)
    every(k, 3.4, k.rnd.uniform(0.1, 0.8), peek)
    return G(x, y, s, inner)


def bee_boxes(x, y, s=1.0):
    inner = ""
    for i, (dx, c) in enumerate(((-90, "#fff4dc"), (90, "#ffe0f0"))):
        inner += (f'<rect x="{dx - 70}" y="-40" width="140" height="40" fill="#8a5a34"/>'
                  f'<rect x="{dx - 64}" y="-120" width="128" height="80" fill="{c}"/><rect x="{dx - 64}" y="-200" width="128" height="80" fill="{mix(c, "#ffd23a", 0.3)}"/>'
                  f'<rect x="{dx - 72}" y="-216" width="144" height="18" rx="4" fill="#c8884a"/><rect x="{dx - 20}" y="-52" width="40" height="8" rx="3" fill="#5a3a1a"/>')
    return G(x, y, s, inner)


@bgkit.theme("orchard", weathers=("clear", "cloudy", "windy", "rain"), arrangements=2)
def orchard(k):
    k.sky()
    k.far_hills(690, ["#b8e68a", "#a2d878"])
    kind = "apple" if k.arr == 0 else "blossom"
    A(k, "far", orchard_rows(k, 760, 0, 0.22, 110, kind) + orchard_rows(k, 800, 1, 0.3, 150, kind))
    k.ground(840, ("#9adc64", "#5fb63e"), flowers=True, wave=8)
    if k.arr == 0:
        A(k, "mid", k.tree(1430, 850, 0.5, "apple") + k.tree(560, 850, 0.45, "apple"))
        A(k, "props", k.tree(230, 980, 1.35, "apple") + k.tree(1720, 990, 1.3, "apple"))
        A(k, "props", ladder(1540, 1000, 1640, 650))
        A(k, "props", basket(1460, 1030, 0.8) + basket(470, 1040, 0.75, "#ff7a3a") + crate(1860, 1060, 0.9) + crate(1820, 980, 0.8, "#7ad04a"))
        A(k, "props", wheelbarrow(k, 140, 1070, 0.8, "apples"))
        apple_drop(k, 300, 780, 1000, 4.2, 0.6)
        apple_drop(k, 1660, 800, 1010, 4.8, 2.4)
        A(k, "props", bird_perch(k, 1830, 900, 0.8, "#4aa8ff"))
        A(k, "props", paper_lanterns(k, 360, 1590, 600, 60, 8))   # strung between the two apple trees
        bees(k, 1700, 760, 2, 120, 60)
    else:
        A(k, "mid", k.fence(800, 0, 1920))
        A(k, "props", k.tree(220, 980, 1.35, "blossom") + k.tree(1680, 990, 1.25, "blossom") + k.tree(1900, 900, 0.8, "blossom"))
        A(k, "props", bee_boxes(1460, 1010, 0.75))
        A(k, "props", bird_house(k, 470, 1010, 0.85))
        A(k, "props", lantern(k, 540, 1015, 0.8))
        A(k, "props", bench(1820, 1060, 0.8))
        bees(k, 1460, 860, 4, 150, 60)
        falling(k, 18, ("#ffb8d8", "#ffd0e4", "#ffffff", "#ff9ac4"), kind="petal", speed=(7, 11))
    k.butterflies(3)
    if k.night:
        k.fireflies(14)


# ============================================================================================ CAMPSITE
def campfire(k, x, y, s=1.0):
    fl = [k.id("cf") for _ in range(3)]
    snow = k.weather == "snow"
    stones = "".join(f'<ellipse cx="{70 * math.cos(a):.0f}" cy="{14 * math.sin(a) + 4:.0f}" rx="22" ry="14" fill="{"#a9a6c0" if i % 2 else "#8e8aa8"}"/>'
                     for i, a in enumerate([j * math.pi / 5 for j in range(10)]))
    logs = ('<path d="M-70 0 L60 -30" stroke="#8a5a34" stroke-width="22" stroke-linecap="round"/><path d="M70 0 L-60 -30" stroke="#a06838" stroke-width="22" stroke-linecap="round"/>'
            '<circle cx="-70" cy="0" r="11" fill="#e8c08a"/><circle cx="70" cy="0" r="11" fill="#e8c08a"/>')
    flames = (f'<g id="{fl[0]}"><path d="M0 -10 Q-60 -40 -40 -110 Q-20 -70 -6 -90 Q0 -160 40 -190 Q24 -120 50 -90 Q66 -60 40 -10z" fill="#ff6a2a"/></g>'
              f'<g id="{fl[1]}"><path d="M0 -10 Q-40 -40 -24 -90 Q-6 -60 6 -110 Q30 -70 34 -40 Q40 -20 24 -10z" fill="#ffb02a"/></g>'
              f'<g id="{fl[2]}"><path d="M4 -10 Q-16 -30 -6 -60 Q6 -46 12 -70 Q26 -40 18 -10z" fill="#fff2a0"/></g>')
    for i, f in enumerate(fl):
        yoyo(k, f"#{f}", {"scaleY": 1.18 - i * 0.04, "scaleX": 0.9, "skewX": 6 if i % 2 else -6, "svgOrigin": "0 -10"}, 0.16 + i * 0.05, i * 0.05)
    sparks = ""
    sp = []
    for i in range(6):
        sid = k.id("spk")
        sp.append(sid)
        sparks += f'<circle id="{sid}" cx="{k.rnd.uniform(-30, 30):.0f}" cy="-60" r="4" fill="#ffd23a" opacity="0"/>'

    def rise(st, t0, t1):
        for i, sid in enumerate(sp):
            d = 1.2 + i * 0.15
            st.tw(f"#{sid}", {"opacity": 1, "y": 0, "x": 0}, t0, "set")
            st.tw(f"#{sid}", {"y": -200, "x": (i - 3) * 14, "opacity": 0, "duration": d, "repeat": nrep(t0, t1, d), "ease": "power1.out"}, t0 + i * 0.2)
    k.anim(rise)
    if snow:
        stones += '<ellipse cx="0" cy="10" rx="110" ry="20" fill="#fff" opacity="0.6"/>'
    A(k, "lights", glow(k, x, y - 60 * s, 380 * s, "#ffa040", 0.55 if k.night else 0.25, flicker=True) + G(x, y, s, flames + sparks))
    smoke(k, x, y - 170 * s, s, "#ffffff" if not k.night else "#8a90b0", 4, 3.0, "props")
    return G(x, y, s, f'<ellipse cx="0" cy="8" rx="110" ry="22" fill="#000" opacity="0.12"/>{stones}{logs}')


def a_tent(k, x, y, s=1.0, col="#ff8a2a"):
    snow = k.weather == "snow"
    dk, lt = mix(col, "#7a2a00", 0.3), mix(col, "#ffffff", 0.25)
    inner = (f'<path d="M-220 0 L0 -300 L60 -300 L280 0z" fill="{dk}"/><path d="M-200 0 L0 -300 L200 0z" fill="{col}"/>'
             f'<path d="M-200 0 L0 -300 L-60 0z" fill="{lt}" opacity="0.6"/>'
             f'<path d="M0 -300 L-70 0 L70 0z" fill="#5a3a3a"/><path d="M0 -300 L-70 0 L-30 0 Q-20 -150 0 -300z" fill="{lt}"/>'
             f'<path d="M0 -300 L0 -330" stroke="#6a4a3a" stroke-width="8"/><path d="M-200 0 L-260 30 M280 0 L320 26" stroke="#e8d8c0" stroke-width="3"/>')
    if snow:
        inner += '<path d="M0 -300 L-70 -200 Q0 -220 50 -230 L60 -300z" fill="#fff"/>'
    if k.night:
        A(k, "lights", G(x, y, s, '<path d="M0 -300 L-70 0 L70 0z" fill="#ffd86a" opacity="0.55"/>') + glow(k, x, y - 80 * s, 200 * s, "#ffd86a", 0.35))
    return G(x, y, s, inner)


def dome_tent(k, x, y, s=1.0, col="#4ab8ff"):
    snow = k.weather == "snow"
    dk = mix(col, "#003060", 0.3)
    inner = (f'<path d="M-200 0 Q-200 -230 0 -240 Q200 -230 200 0z" fill="{col}"/><path d="M60 -236 Q200 -220 200 0 L90 0 Q110 -150 60 -236z" fill="{dk}" opacity="0.5"/>'
             f'<path d="M-200 0 Q-120 -260 0 -240 M200 0 Q120 -260 0 -240" stroke="#ffd23a" stroke-width="8" fill="none"/>'
             f'<path d="M-70 0 Q-70 -150 0 -160 Q70 -150 70 0z" fill="#3a4a6a"/><path d="M-70 0 Q-70 -150 0 -160 L-20 0z" fill="{mix(col, "#ffffff", 0.3)}"/>')
    if snow:
        inner += '<path d="M-150 -150 Q0 -290 150 -150 Q0 -220 -150 -150z" fill="#fff"/>'
    if k.night:
        A(k, "lights", G(x, y, s, '<path d="M-70 0 Q-70 -150 0 -160 Q70 -150 70 0z" fill="#ffd86a" opacity="0.5"/>') + glow(k, x, y - 70 * s, 180 * s, "#ffd86a", 0.3))
    return G(x, y, s, inner)


def camper(k, x, y, s=1.0):
    snow = k.weather == "snow"
    win = "#ffd86a" if k.night else "#bfe6ff"
    inner = (f'<path d="M-200 -40 Q-210 -250 0 -260 Q170 -260 220 -120 Q240 -60 220 -40z" fill="{"#ffd9a8" if snow else "#f4f0e8"}"/>'
             f'<path d="M-205 -120 L230 -120 L232 -90 L-206 -90z" fill="#3ab0a0"/>'
             f'<path d="M-200 -40 L220 -40 Q230 -20 210 -10 L-190 -10 Q-206 -20 -200 -40z" fill="#c8ccd8"/>'
             f'<rect x="-150" y="-220" width="100" height="70" rx="20" fill="{win}" stroke="#c8ccd8" stroke-width="8"/>'
             f'<rect x="20" y="-210" width="70" height="170" rx="16" fill="#3ab0a0"/><circle cx="76" cy="-120" r="6" fill="#ffd23a"/>'
             f'<circle cx="-20" cy="-8" r="40" fill="#4a4a5a"/><circle cx="-20" cy="-8" r="16" fill="#c8ccd8"/><path d="M220 -40 L300 -30" stroke="#8a8aa0" stroke-width="10"/>'
             + "".join(f'<path d="M{-10 + i * 40} -270 L{30 + i * 40} -270 L{40 + i * 40} -230 L{-10 + i * 40} -230z" fill="{"#ff6a5a" if i % 2 else "#fff"}"/>' for i in range(5))
             + '<path d="M-10 -270 L190 -270" stroke="#c8ccd8" stroke-width="8"/>')
    if snow:
        inner += '<path d="M-180 -200 Q-150 -270 0 -268 Q150 -270 200 -180 Q100 -240 0 -244 Q-120 -240 -180 -200z" fill="#fff"/>'
    if k.night:
        A(k, "lights", G(x, y, s, '<rect x="-150" y="-220" width="100" height="70" rx="20" fill="#ffd86a"/>') + glow(k, x - 100 * s, y - 185 * s, 150 * s, "#ffd86a", 0.4))
    return G(x, y, s, inner)


def string_lights(k, pts, n=12):
    """fairy lights hung along a list of (x, y) points (quadratic sag between them)"""
    on = k.night or k.time == "sunset"
    out = ""
    bulbs = ""
    halo = ""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        mx, my = (x0 + x1) / 2, max(y0, y1) + 60
        out += f'<path d="M{x0} {y0} Q{mx} {my} {x1} {y1}" stroke="#4a4a5a" stroke-width="3" fill="none"/>'
        for i in range(1, n):
            t = i / n
            px = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1
            py = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1
            c = ("#ffd23a", "#ff6a8a", "#7ad0ff", "#8aff8a")[i % 4]
            bulbs += f'<ellipse cx="{px:.0f}" cy="{py + 8:.0f}" rx="6" ry="9" fill="{c if on else "#f4f4f4"}"/>'
            halo += f'<ellipse cx="{px:.0f}" cy="{py + 8:.0f}" rx="14" ry="17" fill="{c}" opacity="0.3"/>'
    if on:
        lid = k.id("sl")
        A(k, "lights", f'<g id="{lid}">{halo}{bulbs}</g>')
        yoyo(k, f"#{lid}", {"opacity": 0.7}, 0.8)
    return out + bulbs


def backpack(x, y, s=1.0, col="#ff5a6a"):
    return G(x, y, s, f'<rect x="-40" y="-110" width="80" height="110" rx="24" fill="{col}"/><rect x="-30" y="-60" width="60" height="44" rx="10" fill="{mix(col, "#000000", 0.15)}"/>'
                      f'<path d="M-24 -110 Q0 -136 24 -110" stroke="{mix(col, "#000000", 0.25)}" stroke-width="8" fill="none"/><rect x="-44" y="-12" width="88" height="20" rx="10" fill="#8a5a34"/>')


@bgkit.theme("campsite", weathers=("clear", "cloudy", "windy", "snow"), arrangements=2)
def campsite(k):
    snow = k.weather == "snow"
    k.sky()
    haze = {"morning": "#ffe0c8", "sunset": "#ffb090", "night": "#4a5a9a"}.get(k.time, "#dfeefc")
    A(k, "far", mountain_range(790, [(300, 380, 330), (1000, 300, 380), (1700, 360, 360)], mix("#a8b8e0", haze, 0.3), mix("#8a9cd0", haze, 0.25), capf=0.5 if snow else 0.3))
    A(k, "far", far_pines(k, 790, ("#5fae7e", "#3f8a5a") if not snow else ("#d8e4f2", "#c4d4e8"), 2, (100, 180)))
    k.ground(850, ("#8ed25e", "#5aa83c"), flowers=False, wave=8)
    if k.arr == 0:
        A(k, "ground", f'<ellipse cx="1530" cy="1000" rx="300" ry="70" fill="{"#d8b884" if not snow else "#eef2fa"}"/>')
        A(k, "mid", pine(k, 1640, 880, 1.0) + pine(k, 120, 870, 0.85))
        A(k, "props", a_tent(k, 260, 980, 1.0))
        A(k, "props", backpack(500, 1010, 0.8))
        A(k, "props", campfire(k, 1530, 1010, 0.9))
        A(k, "props", log(1780, 1040, 0.8, snow, 260))
        A(k, "props", pine(k, 1880, 1000, 1.3))
        A(k, "props", lantern_post(k, 470, 960, 0.8))
        A(k, "props", owl(k, 1640, 600, 0.7) if k.night else bird_perch(k, 1650, 610, 0.7, "#ff6a5a"))
        if not snow:
            A(k, "props", grass_clump(k, 60, 1060, 1.0) + shrooms(k, 1880, 1075, 0.5))
    else:
        A(k, "ground", f'<ellipse cx="450" cy="1030" rx="280" ry="60" fill="{"#d8b884" if not snow else "#eef2fa"}"/>')
        A(k, "mid", pine(k, 1900, 880, 1.0) + pine(k, 90, 880, 0.9) + pine(k, 1380, 860, 0.6))
        A(k, "props", dome_tent(k, 210, 960, 0.9, "#4ab8ff"))
        A(k, "props", campfire(k, 470, 1040, 0.75))
        A(k, "props", camper(k, 1630, 1000, 1.0))
        A(k, "props", string_lights(k, [(1500, 735), (1700, 690), (1900, 640)], 8))
        A(k, "props", log(250, 1070, 0.7, snow, 240))
        A(k, "props", backpack(1380, 1040, 0.6, "#ffb02a"))
        A(k, "props", squirrel(k, 1880, 1060, 0.6, flip=True) if not snow else "")
    if not snow:
        k.butterflies(2)
    if k.night:
        k.fireflies(14)


# ============================================================================================ DESERT OASIS
def saguaro(k, x, y, s=1.0, arms=((1, 0.45), (-1, 0.6)), flower=True):
    gid = k.id("sg")
    c, lt, dk = "#4fb05a", "#6cc874", "#3a9046"
    inner = f'<rect x="-34" y="-380" width="68" height="380" rx="34" fill="{c}"/><rect x="-14" y="-370" width="10" height="360" rx="5" fill="{lt}"/><rect x="12" y="-370" width="10" height="360" rx="5" fill="{dk}"/>'
    for side, f in arms:
        ay = -380 * f
        inner += (f'<path d="M{side * 20} {ay + 30:.0f} L{side * 90} {ay + 30:.0f} Q{side * 110} {ay + 30:.0f} {side * 110} {ay:.0f} L{side * 110} {ay - 110:.0f}" '
                  f'stroke="{c}" stroke-width="46" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                  f'<path d="M{side * 104} {ay - 6:.0f} L{side * 104} {ay - 106:.0f}" stroke="{lt}" stroke-width="8" stroke-linecap="round"/>')
        if flower:
            inner += f'<circle cx="{side * 110}" cy="{ay - 136:.0f}" r="12" fill="#ff7ac8"/><circle cx="{side * 110}" cy="{ay - 136:.0f}" r="5" fill="#ffd23a"/>'
    if flower:
        inner += '<circle cx="-10" cy="-392" r="14" fill="#ff7ac8"/><circle cx="14" cy="-388" r="12" fill="#ff5aa8"/><circle cx="2" cy="-396" r="6" fill="#ffd23a"/>'
    swing(k, gid, 0.8, "0 0", 3.0)
    return G(x, y, s, inner, gid)


def barrel_cactus(x, y, s=1.0):
    return G(x, y, s, '<ellipse cx="0" cy="-50" rx="50" ry="54" fill="#5ab864"/><path d="M-30 -96 Q-40 -50 -30 -4 M0 -104 V0 M30 -96 Q40 -50 30 -4" stroke="#3a9046" stroke-width="6" fill="none"/>'
                      '<circle cx="-12" cy="-104" r="10" fill="#ffd23a"/><circle cx="10" cy="-106" r="10" fill="#ff8a3a"/>')


def prickly_pear(x, y, s=1.0):
    pads = ((0, -60, 46, 60, 0), (-46, -130, 36, 48, -25), (44, -140, 38, 50, 20), (0, -190, 30, 40, 0))
    inner = "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{"#5ab864" if i % 2 else "#4aa856"}" transform="rotate({r} {cx} {cy})"/>' for i, (cx, cy, rx, ry, r) in enumerate(pads))
    inner += '<circle cx="-50" cy="-178" r="9" fill="#ff4a8a"/><circle cx="50" cy="-190" r="9" fill="#ff4a8a"/><circle cx="0" cy="-230" r="9" fill="#ff4a8a"/>'
    return G(x, y, s, inner)


def camel(k, x, y, s=1.0, dist=900, period=30.0):
    cid = k.id("cm")
    legs = [k.id("cl") for _ in range(2)]
    c, dk = "#e0a860", "#c08848"
    inner = (f'<g id="{legs[0]}"><path d="M-70 -110 L-80 0 M50 -110 L60 0" stroke="{dk}" stroke-width="20" stroke-linecap="round"/></g>'
             f'<g id="{legs[1]}"><path d="M-50 -110 L-46 0 M70 -110 L76 0" stroke="{c}" stroke-width="20" stroke-linecap="round"/></g>'
             f'<ellipse cx="0" cy="-130" rx="110" ry="50" fill="{c}"/><path d="M-60 -160 Q-30 -240 0 -170 Q30 -230 60 -160z" fill="{c}"/>'
             f'<path d="M90 -140 Q140 -160 150 -230 L178 -230 Q180 -150 110 -110z" fill="{c}"/><ellipse cx="178" cy="-236" rx="40" ry="24" fill="{c}"/>'
             f'<circle cx="184" cy="-246" r="5" fill="#2a1a10"/><path d="M160 -258 l-6 -14 l12 6z" fill="{dk}"/><path d="M-110 -140 q-20 20 -14 50" stroke="{dk}" stroke-width="8" fill="none"/>'
             f'<path d="M-40 -190 Q0 -200 40 -176 L30 -160 Q0 -176 -40 -170z" fill="#ff6a5a"/><path d="M-30 -170 l-4 16 M0 -172 l0 16 M30 -166 l4 16" stroke="#ffd23a" stroke-width="5"/>')
    start = k.rnd.uniform(0, dist * 0.5)

    def walk(st, t0, t1):
        st.tw(f"#{cid}", {"x": start}, t0, "set")
        st.tw(f"#{cid}", {"x": start + dist * (t1 - t0) / period, "duration": t1 - t0, "ease": "none"}, t0)
        st.tw(f"#{cid}", {"y": -6, "duration": 0.45, "yoyo": True, "repeat": nrep(t0, t1, 0.45), "ease": "sine.inOut"}, t0)
        for i, lg in enumerate(legs):
            st.tw(f"#{lg}", {"rotation": 10 if i else -10, "svgOrigin": "0 -110"}, t0, "set")
            st.tw(f"#{lg}", {"rotation": -10 if i else 10, "svgOrigin": "0 -110", "duration": 0.45, "yoyo": True, "repeat": nrep(t0, t1, 0.45), "ease": "sine.inOut"}, t0)
    k.anim(walk)
    return G(x, y, s, inner, cid)


def meerkats(k, x, y, s=1.0, n=3):
    out = f'<ellipse cx="{x + 60 * s:.0f}" cy="{y + 4:.0f}" rx="{150 * s:.0f}" ry="{20 * s:.0f}" fill="#c89a58"/>'
    for i in range(n):
        mid, hid = k.id("mk"), k.id("mh")
        dx = i * 60
        c = "#c8925a"
        body = (f'<g id="{mid}"><ellipse cx="0" cy="-60" rx="20" ry="50" fill="{c}"/><ellipse cx="2" cy="-50" rx="12" ry="34" fill="#f2d2a0"/>'
                f'<path d="M-10 -80 q-12 16 -2 26 M10 -80 q12 16 2 26" stroke="{c}" stroke-width="8" fill="none" stroke-linecap="round"/>'
                f'<g id="{hid}"><ellipse cx="2" cy="-118" rx="18" ry="16" fill="{c}"/><ellipse cx="14" cy="-112" rx="10" ry="7" fill="#f2d2a0"/><circle cx="22" cy="-114" r="3" fill="#2a1a10"/>'
                f'<ellipse cx="-2" cy="-120" rx="6" ry="7" fill="#3a2a1a"/><circle cx="-1" cy="-121" r="3.5" fill="#fff"/><circle cx="-1" cy="-121" r="2" fill="#1a1a1a"/>'
                f'<circle cx="-12" cy="-128" r="5" fill="#8a5a34"/></g></g>')
        cid = k.id("mc")
        out += f'<g transform="translate({x + dx * s:.0f} {y:.0f}) scale({s * (1 - i * 0.12):.2f})"><clipPath id="{cid}"><rect x="-60" y="-200" width="120" height="200"/></clipPath><g clip-path="url(#{cid})">{body}</g></g>'

        def pop(st, t, mid=mid, hid=hid, i=i):
            st.tw(f"#{mid}", {"y": 150}, t, "set")
            st.tw(f"#{mid}", {"y": 0, "duration": 0.35, "ease": "back.out"}, t + i * 0.25)
            st.tw(f"#{hid}", {"rotation": -25, "svgOrigin": "2 -104", "duration": 0.3, "ease": "power1.inOut"}, t + 1.2 + i * 0.1)
            st.tw(f"#{hid}", {"rotation": 20, "svgOrigin": "2 -104", "duration": 0.4, "ease": "power1.inOut"}, t + 2.0)
            st.tw(f"#{hid}", {"rotation": 0, "svgOrigin": "2 -104", "duration": 0.3}, t + 2.8)
            st.tw(f"#{mid}", {"y": 150, "duration": 0.3, "ease": "power2.in"}, t + 3.8 + i * 0.1)
        every(k, 5.0, 0.2 + i * 0.1, pop)
    return out


def tumbleweed(k, y, s=1.0, period=7.0, offset=0.5, layer="props"):
    tid, rid = k.id("tw"), k.id("tr")
    rings = "".join(f'<circle r="{r}" fill="none" stroke="{c}" stroke-width="5" stroke-dasharray="{d} {d * 0.6:.0f}"/>' for r, c, d in ((50, "#c8a060", 30), (36, "#b08848", 22), (22, "#d8b070", 16)))
    rings += "".join(f'<path d="M0 0 L{50 * math.cos(a):.0f} {50 * math.sin(a):.0f}" stroke="#b08848" stroke-width="3"/>' for a in (0.3, 1.5, 2.6, 3.9, 5.1))
    A(k, layer, f'<g transform="translate(-120 {y}) scale({s})"><g id="{tid}"><g id="{rid}">{rings}</g></g></g>')
    sp = period * (0.7 if k.weather == "windy" else 1)

    def roll(st, t0, t1):
        t = t0 + offset
        while t < t1:
            st.tw(f"#{tid}", {"x": 0, "y": 0}, t, "set")
            st.tw(f"#{tid}", {"x": 2200 / s, "duration": sp, "ease": "none"}, t)
            st.tw(f"#{tid}", {"y": -60, "duration": sp / 10, "yoyo": True, "repeat": 9, "ease": "power1.out"}, t)
            t += sp + 2
        st.tw(f"#{rid}", {"rotation": 360 * (t1 - t0 + 1) / 1.2, "svgOrigin": "0 0", "duration": t1 - t0 + 1, "ease": "none"}, t0)
    k.anim(roll)


def lizard(k, x, y, s=1.0):
    lid, tid = k.id("lz"), k.id("lzt")
    inner = (f'<g id="{tid}"><path d="M-40 0 Q-90 10 -120 -10" stroke="#5ac84a" stroke-width="10" fill="none" stroke-linecap="round"/></g>'
             f'<ellipse cx="0" cy="-6" rx="46" ry="14" fill="#5ac84a"/><ellipse cx="50" cy="-10" rx="22" ry="12" fill="#5ac84a"/><circle cx="56" cy="-16" r="4" fill="#1a1a1a"/>'
             f'<path d="M-24 4 l-10 12 M20 4 l10 12 M-20 -14 l-10 -12 M24 -14 l10 -12" stroke="#4ab03a" stroke-width="6" stroke-linecap="round"/>'
             + "".join(f'<circle cx="{dx}" cy="-12" r="4" fill="#ffd23a"/>' for dx in (-20, -4, 12)))
    swing(k, tid, 12, "-40 0", 0.6)

    def dart(st, t):
        st.tw(f"#{lid}", {"x": 70, "duration": 0.25, "ease": "power2.out"}, t)
        st.tw(f"#{lid}", {"x": 0, "duration": 0.3, "ease": "power2.inOut"}, t + 1.6)
    every(k, 3.2, k.rnd.uniform(0.3, 1.2), dart)
    return G(x, y, s, inner, lid)


def desert_tent(k, x, y, s=1.0):
    stripes = "".join(f'<path d="M{-220 + i * 55} -200 L{-165 + i * 55} -200 L{-165 + i * 55} -160 Q{-192 + i * 55} -140 {-220 + i * 55} -160z" fill="{"#ff6a5a" if i % 2 else "#ffd23a"}"/>' for i in range(8))
    inner = (f'<path d="M-220 0 L-200 -200 M220 0 L200 -200" stroke="#8a5a34" stroke-width="12"/>'
             f'<path d="M-240 -200 Q0 -300 240 -200z" fill="#ff8a4a"/>{stripes}'
             f'<path d="M-200 -160 L-120 0 L120 0 L200 -160z" fill="#ffe0b0" opacity="0.9"/><path d="M-60 0 Q0 -150 60 0z" fill="#8a4a3a"/>'
             f'<rect x="-230" y="-10" width="460" height="16" rx="6" fill="#ff6a8a"/>')
    return G(x, y, s, inner)


def oasis_pool(k, cx, cy, rx, ry):
    pid = k.id("op")
    k.defs_add(grad(pid, ["#5ad0e8", "#2fa0c8"]))
    out = (f'<ellipse cx="{cx}" cy="{cy + 10}" rx="{rx + 40}" ry="{ry + 22}" fill="#7ac84a"/><ellipse cx="{cx}" cy="{cy + 4}" rx="{rx + 14}" ry="{ry + 8}" fill="#e8c890"/>'
           f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#{pid})"/>'
           f'<ellipse cx="{cx - rx * 0.3:.0f}" cy="{cy - ry * 0.35:.0f}" rx="{rx * 0.4:.0f}" ry="7" fill="#fff" opacity="0.3"/>')
    for i in range(7):
        a = math.pi * (0.9 + i * 0.2)
        gx, gy = cx + (rx + 30) * math.cos(a), cy + (ry + 14) * math.sin(a) * 0.6 + 8
        out += f'<path d="M{gx:.0f} {gy:.0f} q-6 -30 -16 -40 M{gx:.0f} {gy:.0f} q4 -36 0 -48 M{gx:.0f} {gy:.0f} q10 -28 22 -36" stroke="#4fae3c" stroke-width="6" fill="none" stroke-linecap="round"/>'
    A(k, "ground", out)
    pts = [(cx + k.rnd.uniform(-0.6, 0.6) * rx, cy + k.rnd.uniform(-0.3, 0.5) * ry, k.rnd.uniform(30, 70)) for _ in range(6)]
    water_lines(k, pts, layer="ground")


@bgkit.theme("desert_oasis", weathers=("clear", "cloudy", "windy"), arrangements=2)
def desert_oasis(k):
    k.leaf_cols = ("#f0d4a0", "#e2bc80", "#d4a868")      # wind carries sand and dry grass here
    k.sky()
    haze = {"morning": "#ffe0c8", "sunset": "#ffb090", "night": "#4a5a9a"}.get(k.time, "#fff2dc")
    if k.arr == 0:
        A(k, "far", f'<path d="{wave_path(700, 40, 3, phase=0.4)}" fill="{mix("#f8d8a0", haze, 0.3)}"/><path d="{wave_path(770, 30, 4, phase=2.4)}" fill="{mix("#f2c888", haze, 0.2)}"/>')
        A(k, "far", camel(k, -300, 790, 0.45, 2400, 40))
    else:
        mesa = mix("#e88a5a", haze, 0.3)
        mesa_d = mix("#c86a44", haze, 0.3)
        A(k, "far", f'<path d="M180 790 L230 560 L250 540 L470 540 L490 560 L540 790z" fill="{mesa}"/><path d="M400 540 L470 540 L490 560 L540 790 L430 790z" fill="{mesa_d}"/>'
                    f'<path d="M230 600 L510 600 M220 650 L520 650" stroke="{mesa_d}" stroke-width="8" opacity="0.6"/>'
                    f'<path d="M1180 790 L1220 640 L1236 626 L1360 626 L1376 640 L1410 790z" fill="{mesa}"/><path d="M1320 626 L1360 626 L1376 640 L1410 790 L1340 790z" fill="{mesa_d}"/>'
                    f'<path d="M1500 790 L1520 690 L1530 680 L1560 680 L1570 690 L1590 790z" fill="{mesa_d}"/>')
        A(k, "far", f'<path d="{wave_path(770, 26, 4, phase=1.4)}" fill="{mix("#f2c888", haze, 0.2)}"/>')
    k.ground(845, ("#f8d898", "#e8b870"), tufts=False, flowers=False, wave=16)
    dunes = "".join(f'<path d="M{x0} {y0} Q{x0 + 200} {y0 - 30} {x0 + 420} {y0 + 4}" stroke="#e8b870" stroke-width="6" fill="none" stroke-linecap="round" opacity="0.7"/>'
                    for x0, y0 in ((60, 920), (1300, 900), (700, 1010), (1500, 1040), (200, 1060)))
    A(k, "ground", dunes)
    if k.arr == 0:
        oasis_pool(k, 330, 960, 260, 56)
        A(k, "props", k.tree(130, 898, 1.1, "palm") + k.tree(540, 896, 0.85, "palm") + k.tree(690, 1066, 0.65, "palm"))   # around the pool, not in it
        A(k, "props", reeds(k, 560, 960, 0.5))
        A(k, "props", saguaro(k, 1620, 960, 1.0) + barrel_cactus(1450, 1000, 0.7) + prickly_pear(1840, 1060, 0.8))
        A(k, "props", meerkats(k, 1460, 1060, 0.75))
        A(k, "props", lantern_post(k, 620, 960, 0.7))
        fish_jump(k, 340, 975, 0.5, "#ffb02a", period=4.4, offset=1.4, layer="ground")
        if k.weather == "windy":
            tumbleweed(k, 1040, 0.8, 6, 0.8)
    else:
        oasis_pool(k, 1580, 980, 290, 58)
        A(k, "props", k.tree(1360, 915, 1.0, "palm") + k.tree(1885, 935, 1.15, "palm") + k.tree(1235, 1066, 0.7, "palm"))
        A(k, "props", desert_tent(k, 260, 960, 0.85))
        A(k, "props", lantern(k, 470, 940, 0.9))
        A(k, "props", saguaro(k, 620, 900, 0.55, ((1, 0.5),)) + rock(90, 1060, 0.7, "#e0a070") + lizard(k, 60, 990, 0.7))
        A(k, "props", barrel_cactus(1350, 1040, 0.5))
        tumbleweed(k, 1050, 0.75, 7, 0.4)
