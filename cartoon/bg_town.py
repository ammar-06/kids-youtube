"""Town theme pack for bgkit: soft flat 2D, every look moves.

    town_street        shop row + road with cars and a bus, traffic light | town square with clock tower and cafe
    park_pond          pond with a duck family, big tree, bench | pond across the back, bridge, willow, fountain, boat
    playground         swings, slide, spring rider | climbing tower with tube slide, seesaw, roundabout, kite
    zoo                giraffe and elephant | penguin pool, lion on a rock, monkey on a tree
    school             school with clock tower, flag, bus passing | schoolyard, parked school bus, hoop, paper plane
    market             fruit and flower stalls under string lights | veg stall with swinging scale, balloon seller
    fairground         ferris wheel and carousel | carousel, helter-skelter, swing ship
    train_station      platform with a passing train | country halt with a steam train, signal and water tower
    fairytale_castle   castle on a hill with a winding path | castle gate close by, moat with swans, mushroom house
    construction_site  tower crane, scaffolding, digger | cement mixer, house frame, dump truck
    fire_station       station with open door and fire engine | fire engine with raising ladder, hydrant
    garden_party       picnic table, bunting between trees, balloons | party tent, picnic blanket, pinwheels
"""
import math
import re
import bgkit
from bgkit import mix, grad, rgrad

WALLS = ["#ff9a8a", "#ffd27a", "#9ad0ff", "#c8a8ff", "#a8e0b0", "#ffb8d8", "#ffc49a", "#8fe0d8"]
ROOFS = ["#e8574f", "#5a6a9a", "#ff8a5a", "#7a5aa8", "#3a8a8a"]
BRIGHT = ["#ff5a5f", "#ffbf00", "#2fb84a", "#1f8fff", "#a259ff", "#ff7ac6", "#ff8a3a"]
GLOW = "#ffd86a"
_HEX = re.compile(r'(?<!url\()#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-zA-Z_])')


def theme(name, **kw):
    """bgkit.theme plus bookkeeping: far window lights are only kept where no foreground building hides them"""
    def deco(fn):
        def run(k):
            k._occ, k._farl, k._glows, k._pending = [], [], {}, []
            fn(k)
            keep = [svg for (x, y, svg) in k._farl if not any(x0 - 6 <= x <= x1 + 6 and y >= yt - 10 for (x0, x1, yt) in k._occ)]
            k.L["lights"][0:0] = keep
        bgkit.theme(name, **kw)(run)
        return fn
    return deco


def _tints(k):
    out = []
    if k.kind == "outdoor":
        if k.time in bgkit.TINT:
            out.append(bgkit.TINT[k.time])
        if k.weather in bgkit.TINT_W:
            out.append(bgkit.TINT_W[k.weather])
    elif k.night:
        out.append((bgkit.TINT["night"][0], bgkit.TINT["night"][1] * 0.55))
    return out


def tinted(k, svg):
    """the same colours the multiply tint would give, baked in (for things drawn above the lights layer)"""
    tints = [(tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)), a) for c, a in _tints(k)]

    def rep_(m):
        h = m.group(1)
        if len(h) == 3:
            h = "".join(ch * 2 for ch in h)
        rgb = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
        for tc, a in tints:
            rgb = [v * (1 - a) + v * t / 255 * a for v, t in zip(rgb, tc)]
        return "#" + "".join(f"{round(v):02x}" for v in rgb)
    return _HEX.sub(rep_, svg)


def over_lights(k, layer, svg):
    """props that stand in front of lit windows: at night they go above the glow, pre-tinted"""
    if k.night:
        k.add("lights", tinted(k, svg))
        for g in getattr(k, "_pending", []):
            k.add("lights", g)
        k._pending = []
    else:
        k.add(layer, svg)


def front(k, svg):
    """front layer sits above the kit's time/weather tint, so bake the tint in"""
    k.add("front", tinted(k, svg))


def put(k, layer, svg):
    """layer "over" = a prop in front of something that moves in the lights layer at night"""
    if layer == "over":
        over_lights(k, "props", svg)
    else:
        k.add(layer, svg)


def glow(k, col=GLOW, a=0.5):
    key = (col, a)
    if key not in k._glows:
        gid = k.id("gw")
        k.defs_add(f'<radialGradient id="{gid}"><stop offset="0" stop-color="{col}" stop-opacity="{a}"/><stop offset="0.45" stop-color="{col}" stop-opacity="{a * 0.4:.2f}"/>'
                   f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
        k._glows[key] = gid
    return f"url(#{k._glows[key]})"


def occlude(k, x0, x1, ytop):
    k._occ.append((min(x0, x1), max(x0, x1), ytop))


# ============================================================================================ animation helpers
def rep(t0, t1, d):
    return int((t1 - t0) / d) + 2


def yoyo(k, sel, props, d, delay=0.0, ease="sine.inOut"):
    def f(st, t0, t1):
        st.tw(sel, dict(props, duration=d, yoyo=True, repeat=rep(t0, t1, d), ease=ease), t0 + delay)
    k.anim(f)


def swing(k, sel, a, d, origin, delay=0.0, a0=None):
    """rotate back and forth between a0 (default -a) and a around svg point origin"""
    def f(st, t0, t1):
        st.tw(sel, {"rotation": -a if a0 is None else a0, "svgOrigin": origin}, t0, "set")
        st.tw(sel, {"rotation": a, "svgOrigin": origin, "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "sine.inOut"}, t0 + delay)
    k.anim(f)


def spin(k, sel, dps, origin=None):
    def f(st, t0, t1):
        d = t1 - t0 + 1
        p = {"rotation": dps * d, "duration": d, "ease": "none"}
        if origin:
            p["svgOrigin"] = origin
        else:
            p["transformOrigin"] = "50% 50%"
        st.tw(sel, p, t0)
    k.anim(f)


def flutter(k, cls, a=8, d=0.5):
    """class of hanging things (flags, awning scallops) that flap around their top edge"""
    if k.weather == "windy":
        a, d = a * 1.8, d * 0.6

    def f(st, t0, t1):
        st.tw(f".{cls}", {"rotation": -a, "transformOrigin": "50% 0%"}, t0, "set")
        st.tw(f".{cls}", {"rotation": a, "transformOrigin": "50% 0%", "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "sine.inOut",
                          "stagger": {"each": 0.07, "from": "start"}}, t0)
    k.anim(f)


def cycle_x(st, sel, x0, x1, dur, period, phase, t0, t1):
    """move sel from x0 to x1 in dur seconds, again every period seconds (phase shifts the first pass)"""
    st.tw(sel, {"x": x1}, t0, "set")
    t = t0 - phase
    while t < t1:
        if t + dur > t0:
            if t >= t0:
                st.tw(sel, {"x": x0}, t, "set")
                st.tw(sel, {"x": x1, "duration": dur, "ease": "none"}, t)
            else:
                f = (t0 - t) / dur
                st.tw(sel, {"x": x0 + (x1 - x0) * f}, t0, "set")
                st.tw(sel, {"x": x1, "duration": dur * (1 - f), "ease": "none"}, t0)
        t += period


def mover(k, body, y, dir=1, dur=6.0, gap=3.0, phase=None, layer="props", glow=None, wheels=None, span=(-420, 2340), s=1.0, hide=()):
    """something driving across. body faces right, centred on x=0 with its bottom on y=0.
    hide = boxes (x0, x1, ytop) of things standing in front of it; at night it is clipped out of them"""
    rdir = -dir if k.mirror else dir
    clip = ""
    if hide and k.night:
        cid = k.id("clp")
        holes = "".join(f" M{min(a, b):.0f} {yt:.0f} H{max(a, b):.0f} V3000 H{min(a, b):.0f}z" for a, b, yt in hide)
        k.defs_add(f'<clipPath id="{cid}"><path clip-rule="evenodd" d="M-4000 -4000 H6000 V6000 H-4000z{holes}"/></clipPath>')
        clip = f' clip-path="url(#{cid})"'
    flip = rdir < 0
    sc = f"scale({-s if flip else s:.2f} {s:.2f})"
    x0, x1 = (span[0], span[1]) if rdir > 0 else (span[1], span[0])
    ids = []
    gid = k.id("mv")
    ids.append(gid)
    if k.night and layer != "mid":
        k.add("lights", f'<g{clip}>' + tinted(k, f'<g transform="translate(0 {y:.0f})"><g id="{gid}" transform="translate({x1} 0)"><g transform="{sc}">{body}</g></g></g>') + '</g>')
    else:
        k.add(layer, f'<g transform="translate(0 {y:.0f})"><g id="{gid}" transform="translate({x1} 0)"><g transform="{sc}">{body}</g></g></g>')
    if glow and k.night:
        lid = k.id("mvl")
        ids.append(lid)
        k.add("lights", f'<g{clip}><g transform="translate(0 {y:.0f})"><g id="{lid}" transform="translate({x1} 0)"><g transform="{sc}">{glow}</g></g></g></g>')
    period = dur + gap
    ph = k.rnd.uniform(0, period) if phase is None else phase

    def f(st, t0, t1):
        for sel in ids:
            cycle_x(st, f"#{sel}", x0, x1, dur, period, ph, t0, t1)
        if wheels:
            st.tw(f".{wheels}", {"rotation": 360 * (t1 - t0 + 1) / 0.9, "transformOrigin": "50% 50%", "duration": t1 - t0 + 1, "ease": "none"}, t0)
    k.anim(f)


# ============================================================================================ drawing helpers
def G(x, y, body, s=1.0, flip=False):
    return f'<g transform="translate({x:.0f} {y:.0f}) scale({-s if flip else s:.2f} {s:.2f})">{body}</g>'


def left(k, x, w):
    """left edge of a box that starts at x (theme coords) and is w wide, after mirroring"""
    return k.X(x + w) if k.mirror else x


def wheel(x, y, r, wc, rim="#d8dce6", tyre="#2f2f3f"):
    return (f'<g transform="translate({x} {y})"><g class="{wc}"><circle r="{r}" fill="{tyre}"/><circle r="{r * 0.48:.0f}" fill="{rim}"/>'
            f'<rect x="-3" y="{-r * 0.48:.0f}" width="6" height="{r * 0.96:.0f}" fill="#9aa0b0"/><rect x="{-r * 0.48:.0f}" y="-3" width="{r * 0.96:.0f}" height="6" fill="#9aa0b0"/></g></g>')


def shadow(rx, y=0, op=0.14):
    return f'<ellipse cx="0" cy="{y}" rx="{rx}" ry="{max(6, rx * 0.08):.0f}" fill="#000" opacity="{op}"/>'


def car_svg(col, wc):
    dk = mix(col, "#000000", 0.2)
    return (shadow(122) +
            f'<path d="M-122 -34 Q-124 -74 -92 -78 L-64 -80 Q-44 -126 -4 -128 L38 -128 Q70 -124 90 -80 L114 -74 Q130 -68 128 -36 Q128 -20 112 -20 L-108 -20 Q-122 -20 -122 -34z" fill="{col}"/>'
            f'<path d="M-118 -40 L126 -40 L126 -30 Q126 -20 112 -20 L-108 -20 Q-120 -20 -118 -34z" fill="{dk}" opacity="0.5"/>'
            f'<path d="M-50 -84 Q-34 -116 -6 -118 L10 -118 L10 -84z" fill="#cfeeff"/><path d="M24 -84 L24 -118 L36 -118 Q62 -114 78 -84z" fill="#cfeeff"/>'
            f'<path d="M-40 -88 L-20 -112" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity="0.7"/>'
            f'<path d="M17 -82 v50" stroke="{dk}" stroke-width="3"/><rect x="26" y="-68" width="18" height="5" rx="2" fill="{dk}"/>'
            f'<ellipse cx="120" cy="-60" rx="7" ry="10" fill="#fff6a0"/><rect x="-126" y="-68" width="9" height="16" rx="3" fill="#ff4a4a"/>'
            + wheel(-70, -22, 26, wc) + wheel(74, -22, 26, wc))


def car_glow():
    return ('<path d="M124 -64 L420 -110 L420 -6 L124 -54z" fill="#fff3a0" opacity="0.22"/><circle cx="122" cy="-60" r="22" fill="#fff6a0" opacity="0.6"/>'
            '<circle cx="-122" cy="-60" r="14" fill="#ff6a5a" opacity="0.6"/>')


def bus_svg(col, wc, stripe="#ffffff", school=False):
    dk = mix(col, "#000000", 0.2)
    wins = "".join(f'<rect x="{x}" y="-176" width="62" height="58" rx="10" fill="#cfeeff"/>' for x in range(-226, 130, 76))
    sign = (f'<rect x="-120" y="-206" width="200" height="22" rx="8" fill="{dk}"/>' if school else "")
    return (shadow(250) +
            f'<rect x="-250" y="-196" width="500" height="176" rx="30" fill="{col}"/>{sign}{wins}'
            f'<path d="M190 -186 L236 -186 Q250 -184 250 -160 L250 -110 L190 -110z" fill="#cfeeff"/>'
            f'<rect x="150" y="-176" width="34" height="140" rx="6" fill="{dk}" opacity="0.6"/>'
            f'<rect x="-250" y="-100" width="500" height="16" fill="{stripe}" opacity="0.9"/>'
            f'<rect x="-250" y="-52" width="500" height="32" rx="12" fill="{dk}" opacity="0.5"/>'
            f'<ellipse cx="244" cy="-60" rx="7" ry="11" fill="#fff6a0"/><rect x="-254" y="-72" width="10" height="20" rx="3" fill="#ff4a4a"/>'
            + wheel(-160, -22, 30, wc) + wheel(160, -22, 30, wc))


def bus_glow():
    return ("".join(f'<rect x="{x}" y="-176" width="62" height="58" rx="10" fill="{GLOW}" opacity="0.75"/>' for x in range(-226, 130, 76))
            + '<path d="M250 -64 L560 -110 L560 -4 L250 -52z" fill="#fff3a0" opacity="0.22"/><circle cx="246" cy="-60" r="22" fill="#fff6a0" opacity="0.6"/>')


def van_svg(col, wc, icon=""):
    dk = mix(col, "#000000", 0.2)
    return (shadow(150) +
            f'<path d="M-150 -30 L-150 -170 Q-150 -186 -134 -186 L70 -186 Q96 -186 110 -160 L140 -100 Q154 -94 154 -70 L154 -36 Q154 -20 138 -20 L-136 -20 Q-150 -20 -150 -30z" fill="{col}"/>'
            f'<path d="M78 -172 L100 -172 L128 -108 L78 -108z" fill="#cfeeff"/><rect x="-150" y="-52" width="304" height="20" fill="{dk}" opacity="0.4"/>'
            f'{icon}<ellipse cx="148" cy="-74" rx="6" ry="10" fill="#fff6a0"/>' + wheel(-90, -22, 26, wc) + wheel(96, -22, 26, wc))


def window(k, x, y, w=52, h=66, lit=True, col="#bfe6ff", frame="#ffffff", sill=True, arch=False):
    rx = w / 2 if arch else 10
    on = k.night and lit
    svg = (f'<rect x="{x:.0f}" y="{y:.0f}" width="{w}" height="{h}" rx="{rx:.0f}" fill="{GLOW if on else col}" stroke="{frame}" stroke-width="6"/>'
           + ("" if on else f'<path d="M{x + 10:.0f} {y + h * 0.55:.0f} L{x + w * 0.45:.0f} {y + 12:.0f}" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity="0.55"/>')
           + f'<path d="M{x + w / 2:.0f} {y:.0f} v{h} M{x:.0f} {y + h * 0.5:.0f} h{w}" stroke="{frame}" stroke-width="5"/>'
           + (f'<rect x="{x - 6:.0f}" y="{y + h:.0f}" width="{w + 12}" height="10" rx="4" fill="{frame}"/>' if sill else ""))
    if on:
        k.add("lights", f'<rect x="{x:.0f}" y="{y:.0f}" width="{w}" height="{h}" rx="{rx:.0f}" fill="{GLOW}" opacity="0.8"/>'
                        f'<path d="M{x + w / 2:.0f} {y:.0f} v{h} M{x:.0f} {y + h * 0.5:.0f} h{w}" stroke="#c89a4a" stroke-width="5" opacity="0.6"/>'
                        f'<circle cx="{x + w / 2:.0f}" cy="{y + h / 2:.0f}" r="{w * 1.4:.0f}" fill="{glow(k)}"/>')
    return svg


def awning(k, x, y, w, cols, cls, depth=40):
    """striped shop awning hanging from y, scalloped edge flaps (class cls)"""
    n = max(3, int(w / 46))
    sw = w / n
    out = f'<path d="M{x - 8:.0f} {y:.0f} L{x + w + 8:.0f} {y:.0f} L{x + w + 18:.0f} {y + depth:.0f} L{x - 18:.0f} {y + depth:.0f}z" fill="{cols[0]}"/>'
    for i in range(n):
        if i % 2:
            x0 = x + i * sw
            out += f'<path d="M{x0:.0f} {y:.0f} L{x0 + sw:.0f} {y:.0f} L{x0 + sw + (i + 1 - n / 2) * 36 / n:.0f} {y + depth:.0f} L{x0 + (i - n / 2) * 36 / n:.0f} {y + depth:.0f}z" fill="{cols[1]}"/>'
    for i in range(n):
        x0 = x - 18 + i * (w + 36) / n
        ww = (w + 36) / n
        out += f'<g class="{cls}"><path d="M{x0:.0f} {y + depth - 1:.0f} h{ww:.1f} q0 22 {-ww / 2:.1f} 22 q{-ww / 2:.1f} 0 {-ww / 2:.1f} -22z" fill="{cols[i % 2]}"/></g>'
    return out


def snowcap(x, y, w, h=18):
    return f'<rect x="{x - 6:.0f}" y="{y - h + 4:.0f}" width="{w + 12:.0f}" height="{h}" rx="{h / 2:.0f}" fill="#ffffff"/>'


def building(k, x, base, w, h, wall, roof="flat", roofcol="#e8574f", shop=None, cls=None, door=True, win=True, sign=None, shopglow=True):
    """x = left edge in theme coords (mirrored for odd layouts). shop = awning colours; cls = awning flap class"""
    x = left(k, x, w)
    top = base - h
    occlude(k, x, x + w, top - (min(150, w * 0.45) if roof == "gable" else 20))
    snow = k.weather == "snow"
    out = (f'<rect x="{x:.0f}" y="{top:.0f}" width="{w}" height="{h}" fill="{wall}"/>'
           f'<rect x="{x + w - 26:.0f}" y="{top:.0f}" width="26" height="{h}" fill="#000" opacity="0.06"/>')
    if roof == "flat":
        out += f'<rect x="{x - 10:.0f}" y="{top - 20:.0f}" width="{w + 20}" height="26" rx="8" fill="{roofcol}"/>'
        if snow:
            out += snowcap(x - 10, top - 20, w + 20)
    elif roof == "gable":
        rh = min(150, w * 0.45)
        out += (f'<path d="M{x - 18:.0f} {top + 6:.0f} L{x + w / 2:.0f} {top - rh:.0f} L{x + w + 18:.0f} {top + 6:.0f}z" fill="{roofcol}"/>'
                f'<path d="M{x - 18:.0f} {top + 6:.0f} L{x + w / 2:.0f} {top - rh:.0f} L{x + w + 18:.0f} {top + 6:.0f}" fill="none" stroke="{mix(roofcol, "#000000", 0.2)}" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/>')
        if snow:
            out += f'<path d="M{x - 20:.0f} {top + 4:.0f} L{x + w / 2:.0f} {top - rh - 4:.0f} L{x + w + 20:.0f} {top + 4:.0f} L{x + w - 10:.0f} {top - 10:.0f} L{x + w / 2:.0f} {top - rh + 22:.0f} L{x + 10:.0f} {top - 10:.0f}z" fill="#fff"/>'
        out += window(k, x + w / 2 - 24, top - rh * 0.55, 48, 48, lit=k.rnd.random() < 0.5, arch=True, sill=False)
    elif roof == "dome":
        out += f'<path d="M{x - 6:.0f} {top + 4:.0f} Q{x + w / 2:.0f} {top - w * 0.55:.0f} {x + w + 6:.0f} {top + 4:.0f}z" fill="{roofcol}"/>'
    # upper windows
    if win:
        ybot = base - (190 if shop else 160)
        cols_n = max(1, int((w - 30) / 95))
        gapx = (w - cols_n * 52) / (cols_n + 1)
        y = top + 36
        while y + 66 < ybot:
            for c in range(cols_n):
                out += window(k, x + gapx + c * (52 + gapx), y, lit=k.rnd.random() < 0.7)
            y += 110
    if shop:
        sx0, sx1 = x + 18, x + w - (86 if door else 18)
        on = k.night
        out += (f'<rect x="{sx0:.0f}" y="{base - 128:.0f}" width="{sx1 - sx0:.0f}" height="104" rx="10" fill="{GLOW if on else "#cfeeff"}" stroke="#fff" stroke-width="7"/>'
                f'<rect x="{sx0 - 6:.0f}" y="{base - 26:.0f}" width="{sx1 - sx0 + 12:.0f}" height="26" rx="6" fill="{mix(wall, "#000000", 0.18)}"/>')
        # goods in the window
        for i in range(int((sx1 - sx0 - 20) / 46)):
            gx = sx0 + 30 + i * 46
            out += f'<circle cx="{gx:.0f}" cy="{base - 46:.0f}" r="15" fill="{BRIGHT[(i + int(x)) % len(BRIGHT)]}"/>'
        if not on:
            out += f'<path d="M{sx0 + 20:.0f} {base - 60:.0f} L{sx0 + 60:.0f} {base - 118:.0f}" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity="0.6"/>'
        elif shopglow:
            k.add("lights", f'<rect x="{sx0:.0f}" y="{base - 128:.0f}" width="{sx1 - sx0:.0f}" height="104" rx="10" fill="{GLOW}" opacity="0.75"/>'
                            f'<ellipse cx="{(sx0 + sx1) / 2:.0f}" cy="{base - 76:.0f}" rx="{(sx1 - sx0) * 0.8:.0f}" ry="130" fill="{glow(k)}"/>')
        out += awning(k, x + 4, base - 172, w - 8, shop, cls or k.id("aw"))
    if door:
        dx = x + w - 74 if shop else x + w / 2 - 34
        out += (f'<rect x="{dx:.0f}" y="{base - 124:.0f}" width="62" height="124" rx="{12 if shop else 31}" fill="{mix(wall, "#5a3a2a", 0.55)}"/>'
                f'<rect x="{dx + 12:.0f}" y="{base - 108:.0f}" width="38" height="40" rx="8" fill="{GLOW if k.night else "#cfeeff"}" opacity="0.9"/>'
                f'<circle cx="{dx + 50:.0f}" cy="{base - 56:.0f}" r="5" fill="#ffd23a"/>')
    if sign:   # hanging round sign on a bracket that swings
        sid = k.id("sg")
        bx = x + (w - 10 if not k.mirror else 10)
        by = base - 230
        d = 1 if not k.mirror else -1
        out += (f'<path d="M{bx:.0f} {by:.0f} h{50 * d}" stroke="#5a4a5a" stroke-width="7" stroke-linecap="round"/>'
                f'<g id="{sid}"><path d="M{bx + 40 * d:.0f} {by:.0f} v16" stroke="#5a4a5a" stroke-width="4"/><circle cx="{bx + 40 * d:.0f}" cy="{by + 50:.0f}" r="34" fill="#fff8ec" stroke="{sign[0]}" stroke-width="7"/>'
                f'{sign[1](bx + 40 * d, by + 50)}</g>')
        swing(k, f"#{sid}", 7 if k.weather != "windy" else 14, 1.3, f"{bx + 40 * d:.0f} {by:.0f}")
    return out


def icon_cup(x, y):
    return (f'<path d="M{x - 16:.0f} {y - 12:.0f} h28 v14 q0 14 -14 14 q-14 0 -14 -14z" fill="#a0603a"/>'
            f'<path d="M{x + 12:.0f} {y - 6:.0f} q12 0 12 8 q0 8 -12 8" fill="none" stroke="#a0603a" stroke-width="4"/>'
            f'<path d="M{x - 6:.0f} {y - 18:.0f} q-4 -6 0 -12 M{x + 4:.0f} {y - 18:.0f} q-4 -6 0 -12" stroke="#c8a888" stroke-width="3" fill="none"/>')


def icon_bread(x, y):
    return (f'<path d="M{x - 22:.0f} {y + 10:.0f} Q{x - 24:.0f} {y - 16:.0f} {x:.0f} {y - 16:.0f} Q{x + 24:.0f} {y - 16:.0f} {x + 22:.0f} {y + 10:.0f}z" fill="#e8a858"/>'
            f'<path d="M{x - 8:.0f} {y - 10:.0f} l6 10 M{x + 4:.0f} {y - 10:.0f} l6 10" stroke="#c8884a" stroke-width="4" stroke-linecap="round"/>')


def icon_star(x, y, col="#ffbf00"):
    return f'<path d="M{x:.0f} {y - 20:.0f} l6 13 14 2 -10 10 2 14 -12 -7 -12 7 2 -14 -10 -10 14 -2z" fill="{col}"/>'


def icon_flower(x, y):
    return ("".join(f'<circle cx="{x + 9 * math.cos(a):.1f}" cy="{y + 9 * math.sin(a):.1f}" r="8" fill="#ff7ac6"/>' for a in (0, 1.26, 2.51, 3.77, 5.03))
            + f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6" fill="#ffd23a"/>')


def traffic_light(k, x, base, s=1.0, layer="props"):
    """pole + head (added to layer); the three lamps live in the lights layer so they glow at night"""
    top = base - 340 * s
    svg = (f'<rect x="{x - 7 * s:.0f}" y="{top:.0f}" width="{14 * s:.0f}" height="{340 * s:.0f}" fill="#4a5068"/>'
           f'<ellipse cx="{x:.0f}" cy="{base:.0f}" rx="{30 * s:.0f}" ry="{8 * s:.0f}" fill="#4a5068"/>'
           f'<rect x="{x - 36 * s:.0f}" y="{top - 170 * s:.0f}" width="{72 * s:.0f}" height="{176 * s:.0f}" rx="{18 * s:.0f}" fill="#3a3f52"/>'
           f'<rect x="{x - 36 * s:.0f}" y="{top - 170 * s:.0f}" width="{20 * s:.0f}" height="{176 * s:.0f}" rx="{10 * s:.0f}" fill="#fff" opacity="0.08"/>')
    ids = []
    lamps = ""
    for i, off in enumerate(("#6a2a2a", "#6a5a2a", "#2a5a3a")):
        lid = k.id("tl")
        ids.append(lid)
        cy = top - (140 - i * 52) * s
        halo = (f'<circle id="{lid}h" cx="{x:.0f}" cy="{cy:.0f}" r="{48 * s:.0f}" fill="#fff6c0" opacity="0"/>' if k.night else "")
        lamps += f'{halo}<circle id="{lid}" cx="{x:.0f}" cy="{cy:.0f}" r="{19 * s:.0f}" fill="{off}"/>'
    put(k, layer, svg)
    k.add("lights", lamps)
    on = ("#ff4a4a", "#ffc83a", "#3ae86a")
    off = ("#6a2a2a", "#6a5a2a", "#2a5a3a")
    seq = ((0, 3.0), (2, 3.0), (1, 1.0))   # red, green, amber
    ph = k.rnd.uniform(0, 7)

    def f(st, t0, t1):
        t = t0 - ph
        while t < t1:
            for lamp, d in seq:
                if t + d > t0:
                    tt = max(t, t0)
                    for i in range(3):
                        st.tw(f"#{ids[i]}", {"attr": {"fill": on[i] if i == lamp else off[i]}}, tt, "set")
                        if k.night:
                            st.tw(f"#{ids[i]}h", {"opacity": 0.35 if i == lamp else 0}, tt, "set")
                t += d
    k.anim(f)
    return ""


def lamp(k, x, base, s=1.0, layer=None):
    """kit lamp post; layer="over" puts it above night traffic (re-lighting its lamp on top)"""
    svg = k.lamp_post(x, base, s)
    if layer == "over" and k.night:
        k.add("lights", tinted(k, svg) + f'<g transform="translate({x:.0f} {base:.0f}) scale({s:.2f})"><rect x="-16" y="-344" width="32" height="40" rx="6" fill="#ffe28a"/>'
                        f'<circle cy="-324" r="60" fill="{glow(k, "#ffe28a", 0.6)}"/></g>')
        return ""
    return svg


def planter_tree(k, x, base, s=1.0):
    gid = k.id("pt")
    snow = k.weather == "snow"
    c = ("#e8f2ff", "#d4e2f4", "#ffffff") if snow else ("#5fbf4a", "#4fae3c", "#78d562")
    k.sway(gid, 1.6, "0 -120")
    return G(x, base, f'<rect x="-8" y="-150" width="16" height="130" fill="#8a5a34"/>'
                      f'<g id="{gid}"><circle cy="-200" r="78" fill="{c[0]}"/><circle cx="-50" cy="-160" r="52" fill="{c[1]}"/><circle cx="52" cy="-166" r="56" fill="{c[1]}"/>'
                      f'<circle cx="-16" cy="-246" r="48" fill="{c[2]}"/></g>'
                      f'<path d="M-56 -40 L56 -40 L46 0 L-46 0z" fill="#c8794a"/><rect x="-62" y="-50" width="124" height="16" rx="6" fill="#a8603a"/>', s)


def parasol(col, col2="#ffffff", r=130, h=250, snow=False):
    top = -h - 100
    out = f'<path d="M{-r} {-h} Q{-r * 0.92:.0f} {top} 0 {top} Q{r * 0.92:.0f} {top} {r} {-h}z" fill="{col}"/>'
    n = 5
    for i in (1, 3):
        xa = -r + i * 2 * r / n
        out += f'<path d="M0 {top} L{xa:.0f} {-h} L{xa + 2 * r / n:.0f} {-h}z" fill="{col2}" opacity="0.9"/>'
    if snow:
        out += f'<path d="M{-r * 0.8:.0f} {-h - 40} Q0 {top - 14} {r * 0.8:.0f} {-h - 40} Q0 {top + 30} {-r * 0.8:.0f} {-h - 40}z" fill="#fff"/>'
    for i in range(n):
        x0 = -r + i * 2 * r / n
        out += f'<path d="M{x0:.0f} {-h} q{r / n:.0f} 26 {2 * r / n:.0f} 0z" fill="{col if i % 2 == 0 else col2}"/>'
    return out + f'<circle cy="{top - 6}" r="9" fill="{mix(col, "#000000", 0.2)}"/>'


def bench(x, base, s=1.0, col="#c97a3a"):
    return G(x, base, f'<rect x="-120" y="-118" width="240" height="18" rx="8" fill="{col}"/><rect x="-120" y="-92" width="240" height="18" rx="8" fill="{col}"/>'
                      f'<rect x="-130" y="-60" width="260" height="20" rx="8" fill="{mix(col, "#000000", 0.12)}"/>'
                      f'<path d="M-100 -118 v118 M100 -118 v118" stroke="#4a4a5a" stroke-width="12" stroke-linecap="round"/>' + shadow(120, 0, 0.12), s)


def pigeon(k, x, y, s=1.0, col="#9aa4b8", flip=False):
    hid = k.id("pg")
    body = (f'<ellipse cx="0" cy="-22" rx="26" ry="18" fill="{col}"/><path d="M-22 -26 L-44 -16 L-22 -14z" fill="{mix(col, "#000000", 0.2)}"/>'
            f'<ellipse cx="-4" cy="-24" rx="14" ry="9" fill="{mix(col, "#ffffff", 0.3)}"/>'
            f'<path d="M-4 -4 v4 M6 -4 v4" stroke="#ff8a6a" stroke-width="3"/>'
            f'<g id="{hid}"><circle cx="20" cy="-40" r="11" fill="{mix(col, "#7a5aa8", 0.25)}"/><path d="M30 -41 l9 3 l-9 3z" fill="#ffb43a"/>'
            f'<circle cx="23" cy="-43" r="2.5" fill="#222"/></g>')
    off = k.rnd.uniform(0, 1.6)

    def peck(st, t0, t1):
        t = t0 + off
        while t < t1:
            st.tw(f"#{hid}", {"rotation": 45, "svgOrigin": "10 -30", "duration": 0.14, "yoyo": True, "repeat": 3, "ease": "power1.inOut"}, t)
            t += 1.9
    k.anim(peck)
    return G(x, y, body, s, flip)


def bunting(k, x0, y0, x1, y1, sag, n=None, cols=BRIGHT, layer="props", size=1.0):
    """string of triangle flags between two points (absolute coords), flags flutter"""
    cls = k.id("bt")
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + sag * 2
    n = n or max(4, int(abs(x1 - x0) / (62 * size)))
    out = f'<path d="M{x0:.0f} {y0:.0f} Q{mx:.0f} {my:.0f} {x1:.0f} {y1:.0f}" fill="none" stroke="#8a6a5a" stroke-width="4"/>'
    for i in range(n):
        t = (i + 0.5) / n
        x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1
        y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1
        out += f'<g class="{cls}"><path d="M{x - 22 * size:.0f} {y:.0f} L{x + 22 * size:.0f} {y:.0f} L{x:.0f} {y + 46 * size:.0f}z" fill="{cols[i % len(cols)]}"/></g>'
    k.add(layer, out)
    flutter(k, cls, 9, 0.55)


def string_lights(k, x0, y0, x1, y1, sag, n=None, cols=("#ffd86a", "#ff8a8a", "#8ad8ff", "#a8f0a0"), layer="props"):
    """bulbs on a wire; at night they glow (lights layer) and twinkle"""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + sag * 2
    n = n or max(4, int(abs(x1 - x0) / 60))
    out = f'<path d="M{x0:.0f} {y0:.0f} Q{mx:.0f} {my:.0f} {x1:.0f} {y1:.0f}" fill="none" stroke="#4a4a5a" stroke-width="3"/>'
    glow = ""
    cls = k.id("sl")
    for i in range(n):
        t = (i + 0.5) / n
        x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1
        y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1
        c = cols[i % len(cols)]
        out += f'<rect x="{x - 4:.0f}" y="{y - 2:.0f}" width="8" height="8" fill="#4a4a5a"/><ellipse cx="{x:.0f}" cy="{y + 14:.0f}" rx="8" ry="11" fill="{c if k.night else mix(c, "#ffffff", 0.45)}"/>'
        glow += f'<g class="{cls if i % 2 else cls + "b"}"><circle cx="{x:.0f}" cy="{y + 14:.0f}" r="24" fill="{c}" opacity="0.3"/><ellipse cx="{x:.0f}" cy="{y + 14:.0f}" rx="8" ry="11" fill="{mix(c, "#ffffff", 0.3)}"/></g>'
    k.add(layer, out)
    if k.night:
        k.add("lights", glow)
        yoyo(k, f".{cls}", {"opacity": 0.35}, 0.6)
        yoyo(k, f".{cls}b", {"opacity": 0.5}, 0.8, 0.3)
    else:
        yoyo(k, f".{cls}", {"opacity": 0.6}, 0.9) if False else None


def balloon(k, x, y, col, s=1.0, string=160, layer="props"):
    bid = k.id("bl")
    put(k, layer, G(x, y, f'<g id="{bid}"><path d="M0 70 Q-12 {70 + string * 0.5:.0f} 4 {70 + string}" stroke="#8a8a9a" stroke-width="3" fill="none"/>'
                         f'<ellipse rx="46" ry="58" fill="{col}"/><ellipse cx="-15" cy="-20" rx="10" ry="17" fill="#fff" opacity="0.5"/><path d="M-7 56 L7 56 L0 68z" fill="{col}"/></g>', s))
    d = k.rnd.uniform(1.3, 1.9)
    swing(k, f"#{bid}", 5 if k.weather != "windy" else 12, d, f"0 {70 + string}", k.rnd.uniform(0, 1))
    return bid


def flag_on_pole(k, x, base, h=360, col="#ff5a5f", col2="#ffd23a", s=1.0, layer="props", emblem="star"):
    """forked banner with a border and an emblem in the middle; it ripples"""
    fid = k.id("fl")
    emb = (f'<path d="M70 {-h + 18} l9 18 20 3 -14 14 3 20 -18 -9 -18 9 3 -20 -14 -14 20 -3z" fill="{col2}"/>' if emblem == "star" else
           f'<path d="M70 {-h + 14} Q96 {-h + 44} 82 {-h + 74} Q76 {-h + 62} 70 {-h + 74} Q64 {-h + 62} 58 {-h + 74} Q44 {-h + 44} 70 {-h + 14}z" fill="{col2}"/>')
    fl = (f'<g id="{fid}"><path d="M0 {-h} Q60 {-h - 12} 150 {-h} L118 {-h + 45} L150 {-h + 90} Q60 {-h + 78} 0 {-h + 90}z" fill="{col}"/>'
          f'<path d="M0 {-h + 8} Q60 {-h - 4} 136 {-h + 8}" stroke="#ffffff" stroke-width="6" fill="none" opacity="0.7"/>'
          f'<path d="M0 {-h + 82} Q60 {-h + 70} 136 {-h + 82}" stroke="#ffffff" stroke-width="6" fill="none" opacity="0.7"/>{emb}</g>')
    put(k, layer, G(x, base, f'<rect x="-6" y="{-h - 10}" width="12" height="{h + 10}" fill="#b8c0d0"/><circle cy="{-h - 14}" r="10" fill="#ffd23a"/>{fl}'
                            f'<ellipse cx="0" cy="0" rx="26" ry="7" fill="#8a90a0"/>', s, k.mirror))
    a = 6 if k.weather != "windy" else 12
    yoyo(k, f"#{fid}", {"skewY": a, "scaleX": 0.9, "svgOrigin": f"0 {-h + 45}"}, 0.7 if k.weather != "windy" else 0.4)


def pennant(k, x, y, col="#ff5a5f", s=1.0, layer="mid"):
    """small triangular flag on a short pole (tower tops)"""
    fid = k.id("pn")
    put(k, layer, G(x, y, f'<rect x="-3" y="-80" width="6" height="80" fill="#6a5a6a"/><g id="{fid}"><path d="M3 -80 Q40 -70 76 -62 Q40 -54 3 -44z" fill="{col}"/></g>', s, k.mirror))
    yoyo(k, f"#{fid}", {"scaleX": 0.8, "skewY": 8, "svgOrigin": "3 -62"}, 0.45 if k.weather == "windy" else 0.7, k.rnd.uniform(0, 0.4))


def clock(k, x, y, r=46, rim="#ffd23a"):
    mh, hh = k.id("ck"), k.id("ck")
    svg = (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r + 8}" fill="{rim}"/><circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fffdf4"/>'
           + "".join(f'<circle cx="{x + r * 0.78 * math.cos(a):.1f}" cy="{y + r * 0.78 * math.sin(a):.1f}" r="{r * 0.07:.1f}" fill="#5a4a6a"/>' for a in [i * math.pi / 6 for i in range(12)])
           + f'<rect id="{hh}" x="{x - r * 0.08:.1f}" y="{y - r * 0.5:.1f}" width="{r * 0.16:.1f}" height="{r * 0.5:.1f}" rx="{r * 0.08:.1f}" fill="#ff5a5f"/>'
           f'<rect id="{mh}" x="{x - r * 0.05:.1f}" y="{y - r * 0.75:.1f}" width="{r * 0.1:.1f}" height="{r * 0.75:.1f}" rx="{r * 0.05:.1f}" fill="#3a3a5a"/>'
           f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r * 0.1:.1f}" fill="#3a3a5a"/>')
    spin(k, f"#{mh}", 24, f"{x:.0f} {y:.0f}")
    spin(k, f"#{hh}", 2, f"{x:.0f} {y:.0f}")
    if k.night:
        k.add("lights", f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r * 1.6:.0f}" fill="#fff6c0" opacity="0.15"/>')
    return svg


def cobbles(k, y0, cols=("#e8dcc8", "#dccfb8", "#f0e6d4"), line="#cbbba0"):
    gid = k.id("cb")
    k.defs_add(grad(gid, [cols[2], cols[0]]))
    out = f'<rect x="0" y="{y0}" width="1920" height="{1080 - y0}" fill="url(#{gid})"/>'
    y, row = y0 + 8, 0
    while y < 1080:
        h = 18 + (y - y0) * 0.09
        w = h * 2.1
        x = -(row % 2) * w / 2
        while x < 1920:
            out += f'<rect x="{x + 3:.0f}" y="{y:.0f}" width="{w - 6:.0f}" height="{h - 5:.0f}" rx="{h * 0.35:.0f}" fill="{cols[k.rnd.randrange(3)]}" stroke="{line}" stroke-width="2"/>'
            x += w
        y += h
        row += 1
    if k.weather == "snow":
        out += f'<rect x="0" y="{y0}" width="1920" height="{1080 - y0}" fill="#ffffff" opacity="0.75"/>'
    return out


def pavement(k, y0, col=("#f2e8da", "#e2d4c0"), line="#d6c6ae"):
    gid = k.id("pv")
    k.defs_add(grad(gid, list(col)))
    out = f'<rect x="0" y="{y0}" width="1920" height="{1080 - y0}" fill="url(#{gid})"/>'
    y, i = y0, 0
    while y < 1080:
        h = 40 + i * 14
        out += f'<rect x="0" y="{y:.0f}" width="1920" height="3" fill="{line}"/>'
        for x in range(-40 + (i % 2) * 90, 1960, 180):
            out += f'<rect x="{x}" y="{y:.0f}" width="3" height="{h}" fill="{line}"/>'
        y += h
        i += 1
    if k.weather == "snow":
        out += f'<rect x="0" y="{y0}" width="1920" height="{1080 - y0}" fill="#ffffff" opacity="0.7"/>'
    return out


def road(k, y0, y1, dashes=True):
    gid = k.id("rd")
    k.defs_add(grad(gid, ["#80869a", "#6a7084"]))
    out = f'<rect x="0" y="{y0}" width="1920" height="{y1 - y0}" fill="url(#{gid})"/>'
    if dashes:
        ym = (y0 + y1) / 2
        out += "".join(f'<rect x="{x}" y="{ym - 4:.0f}" width="90" height="8" rx="4" fill="#ffffff" opacity="0.85"/>' for x in range(20, 1920, 190))
    if k.weather == "snow":
        out += f'<rect x="0" y="{y0}" width="1920" height="10" fill="#fff" opacity="0.8"/><rect x="0" y="{y1 - 10}" width="1920" height="10" fill="#fff" opacity="0.8"/>'
    if k.weather == "rain":
        out += "".join(f'<ellipse cx="{x}" cy="{y0 + (y1 - y0) * 0.6:.0f}" rx="70" ry="6" fill="#fff" opacity="0.18"/>' for x in range(120, 1920, 420))
    return out


def kerb(y, h=14, col="#d0c6b8"):
    return f'<rect x="0" y="{y}" width="1920" height="{h}" fill="{col}"/><rect x="0" y="{y + h - 4}" width="1920" height="4" fill="#000" opacity="0.08"/>'


def postbox(x, base, s=1.0):
    return G(x, base, '<path d="M-36 0 L-36 -130 Q-36 -170 0 -170 Q36 -170 36 -130 L36 0z" fill="#e8423a"/><rect x="-42" y="-130" width="84" height="16" rx="6" fill="#c8322a"/>'
                      '<rect x="-20" y="-104" width="40" height="8" rx="4" fill="#5a1a1a"/><rect x="-42" y="-10" width="84" height="12" rx="4" fill="#c8322a"/>'
                      '<rect x="14" y="-162" width="10" height="150" rx="5" fill="#fff" opacity="0.15"/>', s)


def hydrant(x, base, s=1.0):
    return G(x, base, '<rect x="-28" y="-90" width="56" height="90" rx="14" fill="#e8423a"/><path d="M-32 -90 Q0 -130 32 -90z" fill="#e8423a"/>'
                      '<rect x="-36" y="-96" width="72" height="12" rx="6" fill="#c8322a"/><rect x="-46" y="-60" width="92" height="18" rx="8" fill="#c8322a"/>'
                      '<circle cy="-120" r="8" fill="#c8322a"/><rect x="-34" y="-8" width="68" height="10" rx="4" fill="#c8322a"/>'
                      '<rect x="10" y="-86" width="8" height="76" rx="4" fill="#fff" opacity="0.2"/>', s)


def ducks(k, cx, cy, span, n=3, s=1.0, ice=False, dur=4.0):
    """mother duck + ducklings paddling left and right (turning round at each end)"""
    oid, fid = k.id("dko"), k.id("dkf")
    body = ""
    for i in range(n):
        sc = 1.0 if i == 0 else 0.55
        dx = -i * 62 - (10 if i else 0)
        col = "#ffffff" if i == 0 else "#ffd23a"
        body += (f'<g transform="translate({dx} 0) scale({sc})">'
                 + ("" if ice else '<ellipse cx="0" cy="4" rx="54" ry="10" fill="#ffffff" opacity="0.35"/>')
                 + f'<ellipse cx="0" cy="-12" rx="40" ry="22" fill="{col}"/><path d="M-36 -18 L-52 -30 L-40 -8z" fill="{col}"/>'
                 f'<ellipse cx="-4" cy="-16" rx="18" ry="10" fill="{mix(col, "#000000", 0.08)}"/>'
                 f'<circle cx="30" cy="-36" r="17" fill="{col}"/><path d="M44 -36 l17 3 l-17 6z" fill="#ff8a1a"/><circle cx="34" cy="-40" r="3" fill="#222"/></g>')
    k.add("props", f'<g transform="translate({cx:.0f} {cy:.0f}) scale({s:.2f})"><g id="{oid}"><g id="{fid}">{body}</g></g></g>')

    def f(st, t0, t1):
        t, sgn = t0, 1 if not k.mirror else -1
        st.tw(f"#{oid}", {"x": -span / 2 * sgn}, t0, "set")
        st.tw(f"#{fid}", {"scaleX": sgn, "transformOrigin": "50% 50%"}, t0, "set")
        cur = -span / 2 * sgn
        while t < t1:
            cur = -cur
            st.tw(f"#{oid}", {"x": cur, "duration": dur, "ease": "sine.inOut"}, t)
            st.tw(f"#{fid}", {"scaleX": 1 if cur > 0 else -1, "transformOrigin": "50% 50%", "duration": 0.3}, t + dur)
            t += dur + 0.4
        if not ice:
            st.tw(f"#{fid}", {"y": -4, "duration": 0.4, "yoyo": True, "repeat": rep(t0, t1, 0.4), "ease": "sine.inOut"}, t0)
    k.anim(f)


def ripples(k, cx, cy, n=3, rx=60, layer="props"):
    for i in range(n):
        rid = k.id("rp")
        x = cx + k.rnd.uniform(-1, 1) * rx * 2
        y = cy + k.rnd.uniform(-8, 8)
        k.add(layer, f'<ellipse id="{rid}" cx="{x:.0f}" cy="{y:.0f}" rx="16" ry="4" fill="none" stroke="#e8f8ff" stroke-width="3" opacity="0.9"/>')
        d = 1.6 + i * 0.3

        def f(st, t0, t1, rid=rid, d=d, i=i):
            st.tw(f"#{rid}", {"attr": {"rx": 70, "ry": 14}, "opacity": 0, "duration": d, "repeat": rep(t0, t1, d), "ease": "power1.out"}, t0 + i * 0.5)
        k.anim(f)


def reeds(k, x, y, n=5, s=1.0):
    cls = k.id("rd")
    out = ""
    for i in range(n):
        dx = (i - n / 2) * 14
        h = 70 + (i * 37) % 50
        out += (f'<g class="{cls}"><path d="M{dx:.0f} 0 Q{dx + 4:.0f} {-h / 2:.0f} {dx:.0f} {-h:.0f}" stroke="#4a8a3a" stroke-width="5" fill="none"/>'
                + (f'<ellipse cx="{dx:.0f}" cy="{-h - 10:.0f}" rx="6" ry="16" fill="#8a5a34"/>' if i % 2 == 0 else
                   f'<path d="M{dx:.0f} 0 Q{dx + 20:.0f} {-h * 0.5:.0f} {dx + 26:.0f} {-h * 0.8:.0f}" stroke="#5aa048" stroke-width="5" fill="none"/>') + '</g>')

    def f(st, t0, t1):
        a = 8 if k.weather == "windy" else 4
        st.tw(f".{cls}", {"rotation": -a, "transformOrigin": "50% 100%"}, t0, "set")
        st.tw(f".{cls}", {"rotation": a, "transformOrigin": "50% 100%", "duration": 1.4, "yoyo": True, "repeat": rep(t0, t1, 1.4), "ease": "sine.inOut", "stagger": 0.15}, t0)
    k.anim(f)
    return G(x, y, out, s)


def ground_grass(k, y, cols=("#9adc64", "#5fb63e"), flowers=True):
    k.ground(y, cols, flowers=flowers)


def far_town(k, y, cols=("#b8c8ea", "#cad6f0")):
    """soft distant roofs (houses with gables) instead of tower blocks"""
    for j, c in enumerate(cols):
        x = -30 + j * 60
        while x < 1960:
            w = k.rnd.uniform(90, 150)
            h = k.rnd.uniform(60, 150) - j * 30
            roof = k.rnd.random() < 0.6
            d = f'M{x:.0f} {y + 40} L{x:.0f} {y - h:.0f} '
            d += (f'L{x + w / 2:.0f} {y - h - w * 0.4:.0f} L{x + w:.0f} {y - h:.0f} ' if roof else f'L{x + w:.0f} {y - h:.0f} ')
            d += f'L{x + w:.0f} {y + 40}z'
            k.add("far", f'<path d="{d}" fill="{c}"/>')
            if k.night:
                for wy in range(int(y - h + 20), int(y), 36):
                    for wx in range(int(x + 16), int(x + w - 20), 30):
                        if k.rnd.random() < 0.4:
                            k._farl.append((wx, wy, f'<rect x="{wx}" y="{wy}" width="12" height="15" rx="3" fill="#ffe28a" opacity="{0.45 + 0.4 * k.rnd.random():.2f}"/>'))
            x += w + k.rnd.uniform(-10, 20)


def sky(k, horizon=760, sun_x=None, sun_y=None):
    """kit sky; sun_x/sun_y move the sun (theme coords) so it does not hide behind a tall prop"""
    if sun_x is None:
        k.sky(horizon=horizon)
        return
    k.sky(sun=False, horizon=horizon)
    if not k.night and k.weather in ("clear", "windy"):
        if k.time == "sunset":
            k.sun(k.X(sun_x), sun_y or horizon - 150, 120, ("#fff2c0", "#ffb060", "#ff7a3a"), face=True)
        elif k.time == "morning":
            k.sun(k.X(sun_x), sun_y or 260, 90, face=True)
        else:
            k.sun(k.X(sun_x), sun_y or 150, 84, face=True)
        k.L["sky"].insert(1, k.L["sky"].pop())


def kite(k, x, y, col="#ff5a5f", col2="#ffd23a", s=1.0, sx=1980, sy=760):
    """kite on a string that runs off the side of the picture (sx, sy theme coords)"""
    if k.night or k.weather in ("rain", "snow"):
        return
    kid, tid = k.id("kt"), k.id("kt")
    x, sxr = k.X(x), k.X(sx)
    tail = "".join(f'<path d="M{-10 + 22 * (i % 2)} {100 + i * 36} l-12 -8 l0 16z M{-10 + 22 * (i % 2)} {100 + i * 36} l12 -8 l0 16z" fill="{BRIGHT[i % len(BRIGHT)]}"/>' for i in range(4))
    k.add("sky", f'<path d="M{x:.0f} {y + 80 * s:.0f} Q{(x + sxr) / 2:.0f} {(y + sy) / 2 + 120:.0f} {sxr:.0f} {sy}" stroke="#fff" stroke-width="2" fill="none" opacity="0.6"/>'
                 + G(x, y, f'<g id="{kid}"><path d="M0 -70 L54 0 L0 84 L-54 0z" fill="{col}"/><path d="M0 -70 L54 0 L0 0z" fill="{col2}"/><path d="M0 0 L-54 0 L0 84z" fill="{col2}"/>'
                           f'<path d="M0 -70 V84 M-54 0 H54" stroke="#fff" stroke-width="4" opacity="0.8"/>'
                           f'<g id="{tid}"><path d="M0 84 Q-24 120 0 156 Q24 192 0 228" stroke="#8a6a5a" stroke-width="3" fill="none"/>{tail}</g></g>', s))
    w = k.weather == "windy"
    swing(k, f"#{kid}", 10 if w else 6, 1.1 if w else 1.8, "0 84")
    yoyo(k, f"#{kid}", {"y": -30}, 2.3)
    yoyo(k, f"#{tid}", {"skewX": 14, "svgOrigin": "0 84"}, 0.5 if w else 0.8)


def duck_house(x, base, s=1.0):
    return G(x, base, '<rect x="-6" y="-80" width="12" height="90" fill="#8a5a34"/><rect x="-60" y="-96" width="120" height="16" rx="6" fill="#a0703a"/>'
                      '<rect x="-46" y="-170" width="92" height="76" rx="6" fill="#ffd27a"/><path d="M-62 -164 L0 -214 L62 -164z" fill="#e8574f"/>'
                      '<path d="M-20 -94 L-20 -128 Q0 -148 20 -128 L20 -94z" fill="#6a4a3a"/>', s)


def tree(k, x, y, s=1.0, kind="round"):
    """kit tree that also hides far night windows behind it"""
    occlude(k, x - 190 * s, x + 190 * s, y - 380 * s)
    return k.tree(x, y, s, kind)


def far_city(k, y=700, cols=("#b4c4e8", "#c8d4f0")):
    """like the kit skyline, but its night windows are hidden behind foreground buildings"""
    for j, c in enumerate(cols):
        x = -20 + j * 50
        while x < 1940:
            w = k.rnd.uniform(70, 150)
            h = k.rnd.uniform(140, 340) - j * 60
            k.add("far", f'<rect x="{x:.0f}" y="{y - h:.0f}" width="{w:.0f}" height="{h + 40:.0f}" rx="8" fill="{c}"/>')
            if k.night:
                for wy in range(int(y - h + 20), int(y), 34):
                    for wx in range(int(x + 12), int(x + w - 16), 26):
                        if k.rnd.random() < 0.4:
                            k._farl.append((wx, wy, f'<rect x="{wx}" y="{wy}" width="12" height="16" rx="2" fill="#ffe28a" opacity="{0.5 + 0.4 * k.rnd.random():.2f}"/>'))
            x += w + k.rnd.uniform(6, 30)


# ============================================================================================ town_street
@theme("town_street", weathers=("clear", "cloudy", "windy", "rain", "snow"), arrangements=2)
def town_street(k):
    X = k.X
    if k.arr == 0:
        k.sky(horizon=700)
        far_city(k, 660, ("#b4c4e8", "#c8d4f0"))
        aw = k.id("aw")
        row = [(-20, 290, 450, "gable", None, None), (270, 250, 380, "flat", ("#ff5a5f", "#ffffff"), (ROOFS[1], icon_cup)),
               (520, 270, 300, "flat", ("#2fb84a", "#ffffff"), None), (790, 300, 290, "gable", ("#ffbf00", "#ffffff"), None),
               (1090, 260, 310, "flat", ("#1f8fff", "#ffffff"), None), (1350, 270, 390, "flat", ("#ff7ac6", "#ffffff"), (ROOFS[0], icon_bread)),
               (1620, 320, 460, "gable", None, None)]
        for i, (x, w, h, roof, shop, sign) in enumerate(row):
            k.add("mid", building(k, x, 770, w, h, WALLS[(i * 3) % len(WALLS)], roof, ROOFS[i % len(ROOFS)], shop, aw, sign=sign))
        flutter(k, aw, 5, 0.6)
        k.add("ground", f'<rect x="0" y="766" width="1920" height="26" fill="#e8e0d4"/>' + road(k, 792, 880) + kerb(880) + pavement(k, 894))
        if k.weather == "rain":
            k.puddles(900)
        # traffic: far lane goes left, near lane goes right
        w1, w2, w3 = k.id("wh"), k.id("wh"), k.id("wh")
        mover(k, bus_svg("#ff5a5f", w1), 840, -1, 7.5, 6.0, glow=bus_glow(), wheels=w1, s=0.82)
        mover(k, car_svg("#1f8fff", w2), 878, 1, 4.2, 3.4, glow=car_glow(), wheels=w2)
        mover(k, car_svg("#ffbf00", w3), 878, 1, 4.6, 3.8, glow=car_glow(), wheels=w3)
        traffic_light(k, X(440), 912, 1.0, "over")
        put(k, "over", lamp(k, X(110), 916, 1.05, "over") + lamp(k, X(1830), 916, 1.05, "over"))
        put(k, "over", postbox(X(1480), 930))
        put(k, "over", planter_tree(k, X(1660), 940, 1.0))
        k.add("props", pigeon(k, X(300), 1010, 1.0) + pigeon(k, X(1560), 1040, 1.1, "#b0a8c0", True))
        front(k, G(X(1900), 1092, '<rect x="-80" y="-60" width="160" height="60" rx="20" fill="#c8794a"/>', 1.0) + k.bush(X(1900), 1050, 0.8, berries="#ff6f91"))
    else:
        sky(k, 720, 1100)
        k.far_hills(660, ["#c0e49a", "#a8d888"] if k.weather != "snow" else ["#eef4fa", "#e0e8f2"])
        far_town(k, 760)
        # cafe on the left
        aw = k.id("aw")
        k.add("mid", building(k, -30, 820, 470, 390, "#ffe6b8", "flat", "#a0603a", ("#ff5a5f", "#ffffff"), aw, sign=("#a0603a", icon_cup)))
        flutter(k, aw, 5, 0.6)
        # low houses behind the square, a little lane with small cars
        for i, (x, w, h) in enumerate(((440, 230, 250), (680, 260, 210), (950, 240, 260), (1200, 230, 220))):
            k.add("mid", building(k, x, 780, w, h, WALLS[(i * 2 + 1) % len(WALLS)], "gable" if i % 2 else "flat", ROOFS[(i + 2) % len(ROOFS)], None, door=True))
        k.add("ground", road(k, 780, 826, dashes=False) + kerb(826, 10) + cobbles(k, 836))
        w1, w2 = k.id("wh"), k.id("wh")
        mover(k, car_svg("#a259ff", w1), 818, 1, 6.0, 5.0, glow=car_glow(), wheels=w1, s=0.6, layer="mid")
        mover(k, van_svg("#2fb84a", w2), 818, -1, 7.0, 6.5, glow=None, wheels=w2, s=0.6, layer="mid")
        # clock tower on the right
        tx = X(1640)
        tw = 230
        tl = tx - tw / 2
        snow = k.weather == "snow"
        tower = (f'<rect x="{tl:.0f}" y="300" width="{tw}" height="540" fill="#f2d8b0"/><rect x="{tl + tw - 30:.0f}" y="300" width="30" height="540" fill="#000" opacity="0.06"/>'
                 f'<rect x="{tl - 14:.0f}" y="290" width="{tw + 28}" height="26" rx="8" fill="#c8794a"/>'
                 f'<path d="M{tl - 20:.0f} 300 L{tx:.0f} 120 L{tl + tw + 20:.0f} 300z" fill="#5a6a9a"/>'
                 + (f'<path d="M{tl - 22:.0f} 298 L{tx:.0f} 116 L{tl + tw + 22:.0f} 298 L{tl + tw:.0f} 280 L{tx:.0f} 150 L{tl:.0f} 280z" fill="#fff"/>' if snow else "")
                 + window(k, tx - 30, 560, 60, 90, lit=True, arch=True) + window(k, tx - 30, 690, 60, 90, lit=False, arch=True)
                 + f'<rect x="{tx - 50:.0f}" y="740" width="100" height="100" rx="50" fill="#a0603a"/>'
                 + clock(k, tx, 410, 70, "#ffd23a"))
        k.add("mid", tower)
        occlude(k, tl - 20, tl + tw + 20, 120)
        pennant(k, tx, 124, "#ff5a5f", 1.0)
        # cafe tables with parasols
        for i, x in enumerate((120, 360)):
            pid = k.id("pa")
            col = ("#ff5a5f", "#2fb84a")[i]
            over_lights(k, "props", G(X(x), 960, f'<rect x="-5" y="-260" width="10" height="260" fill="#8a8a9a"/>'
                                                  f'<g id="{pid}">{parasol(col, "#ffffff", 125, 250, k.weather == "snow")}</g>'
                                                  f'<ellipse cx="0" cy="-80" rx="70" ry="14" fill="#fff"/><rect x="-6" y="-80" width="12" height="80" fill="#8a8a9a"/>'
                                                  f'<path d="M-96 0 L-90 -64 Q-90 -76 -78 -76 L-60 -76 L-60 -40 M-60 -40 L-60 0" stroke="{col}" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                                                  f'<path d="M96 0 L90 -64 Q90 -76 78 -76 L60 -76 L60 -40 M60 -40 L60 0" stroke="{col}" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                                                  f'<rect x="-30" y="-104" width="20" height="24" rx="5" fill="#fff8ec" stroke="#c8a888" stroke-width="3"/>'
                                                  f'<path d="M-24 -110 q-4 -8 0 -14" stroke="#c8c8d8" stroke-width="3" fill="none"/>' + shadow(100, 0, 0.1)))
            yoyo(k, f"#{pid}", {"y": -4, "scaleX": 1.02, "transformOrigin": "50% 100%"}, 0.8 if k.weather == "windy" else 1.6, i * 0.4)
        bunting(k, X(440), 436, X(1515), 300, 22)
        k.add("props", G(X(1440), 900, '<path d="M-60 0 L60 0 L50 -60 L-50 -60z" fill="#c8794a"/><rect x="-66" y="-70" width="132" height="16" rx="6" fill="#a8603a"/>', 1.0)
              + "".join(f'<circle cx="{X(1440) + dx:.0f}" cy="{830 + abs(dx) * 0.2:.0f}" r="16" fill="{c}"/>' for dx, c in ((-36, "#ff7ac6"), (0, "#ffd23a"), (36, "#ff5a5f")))
              if k.weather != "snow" else G(X(1440), 900, '<path d="M-60 0 L60 0 L50 -60 L-50 -60z" fill="#c8794a"/><rect x="-66" y="-70" width="132" height="16" rx="6" fill="#a8603a"/><ellipse cy="-72" rx="62" ry="14" fill="#fff"/>'))
        k.add("props", lamp(k, X(1450) if False else X(1880), 930, 1.0))
        k.add("props", pigeon(k, X(1320), 1000, 1.0) + pigeon(k, X(1400), 1030, 0.9, "#b0a8c0", True) + pigeon(k, X(600), 1050, 1.0, "#a8b0c0"))
    k.butterflies(1)


# ============================================================================================ park_pond
def willow(k, x, base, s=1.0):
    gid = k.id("wl")
    snow = k.weather == "snow"
    c1, c2, c3 = ("#cfe2d6", "#bcd4c6", "#e4f0ea") if snow else ("#7cc456", "#68b448", "#94d468")
    strands = "".join(f'<path d="M{dx} {-330 + abs(dx) * 0.4:.0f} Q{dx * 1.25:.0f} {-180:.0f} {dx * 1.15:.0f} {-50 - (i % 4) * 18}" stroke="{(c1, c2, c3)[i % 3]}" stroke-width="{16 if snow else 22}" stroke-linecap="round" fill="none"/>'
                      for i, dx in enumerate(range(-180, 190, 20)))
    body = (f'<path d="M-24 0 Q-14 -160 -30 -280 L30 -280 Q14 -160 24 0z" fill="#8a5a34"/>'
            f'<g id="{gid}"><ellipse cx="0" cy="-320" rx="190" ry="110" fill="{c2}"/><ellipse cx="-40" cy="-360" rx="120" ry="80" fill="{c3}"/>{strands}'
            + ('<path d="M-180 -350 Q-100 -450 0 -432 Q110 -440 186 -340 Q100 -400 0 -390 Q-100 -400 -180 -350z" fill="#fff"/>' if snow else "") + '</g>')
    k.sway(gid, 2.0, "0 -300", 3.0)
    return G(x, base, body, s)


def pond_svg(k, cx, cy, rx, ry, lilies=True):
    ice = k.weather == "snow"
    gid = k.id("pw")
    k.defs_add(grad(gid, ["#dff0ff", "#c0dcf4"] if ice else ["#7cd4f4", "#3a9ad8"]))
    out = (f'<ellipse cx="{cx:.0f}" cy="{cy + 6:.0f}" rx="{rx + 26:.0f}" ry="{ry + 16:.0f}" fill="{"#e8f0f8" if ice else "#6ab04a"}"/>'
           f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx}" ry="{ry}" fill="url(#{gid})"/>'
           f'<ellipse cx="{cx - rx * 0.3:.0f}" cy="{cy - ry * 0.35:.0f}" rx="{rx * 0.35:.0f}" ry="{ry * 0.12:.0f}" fill="#fff" opacity="0.4"/>')
    for i in range(int(rx / 30)):
        a = math.pi * (0.05 + 0.9 * i / max(1, int(rx / 30) - 1))
        out += f'<ellipse cx="{cx + (rx + 14) * math.cos(a):.0f}" cy="{cy + (ry + 6) * math.sin(a):.0f}" rx="18" ry="10" fill="{"#d8e2ee" if ice else "#b8bcc8"}"/>'
    if lilies and not ice:
        for i in range(4):
            lx = cx + k.rnd.uniform(-0.7, 0.7) * rx
            ly = cy + k.rnd.uniform(-0.4, 0.5) * ry
            out += (f'<path d="M{lx:.0f} {ly:.0f} m-26 0 a26 9 0 1 0 52 0 a26 9 0 1 0 -52 0z" fill="#3fa34a"/><path d="M{lx:.0f} {ly:.0f} l20 -6 l0 10z" fill="{mix("#3a9ad8", "#7cd4f4", 0.5)}"/>'
                    + (f'<circle cx="{lx - 8:.0f}" cy="{ly - 6:.0f}" r="8" fill="#ff8ac6"/><circle cx="{lx - 8:.0f}" cy="{ly - 6:.0f}" r="3" fill="#ffd23a"/>' if i % 2 == 0 else ""))
    return out


def fountain(k, x, base, s=1.0):
    """stone basin with jets; water flows (dash offset) and drops fall"""
    ice = k.weather == "snow"
    jets = ""
    ids = []
    if not ice:
        for i, (dx, h) in enumerate(((-60, 120), (0, 200), (60, 120))):
            jid = k.id("jt")
            ids.append(jid)
            ex = dx * 2.0
            jets += (f'<path id="{jid}" d="M{dx * 0.2:.0f} -110 Q{dx * 0.6:.0f} {-110 - h * 1.6:.0f} {ex:.0f} -70" fill="none" stroke="#bfeaff" stroke-width="10" '
                     f'stroke-linecap="round" stroke-dasharray="26 14" opacity="0.9"/>')
    body = (f'<ellipse cx="0" cy="-30" rx="170" ry="36" fill="#c8ccd8"/><rect x="-170" y="-70" width="340" height="40" fill="#b8bcc8"/>'
            f'<ellipse cx="0" cy="-70" rx="170" ry="34" fill="#d8dce6"/><ellipse cx="0" cy="-70" rx="150" ry="24" fill="{"#e8f4ff" if ice else "#7cd4f4"}"/>'
            f'<rect x="-18" y="-130" width="36" height="64" fill="#c8ccd8"/><ellipse cx="0" cy="-130" rx="60" ry="14" fill="#d8dce6"/>{jets}')
    for jid in ids:
        k.anim(lambda st, t0, t1, jid=jid: st.tw(f"#{jid}", {"strokeDashoffset": -40 * (t1 - t0 + 1) * 3, "duration": t1 - t0 + 1, "ease": "none"}, t0))
    return G(x, base, body, s)


def rowboat(k, y, s=0.7, layer="props"):
    bid = k.id("bt")
    rdir = -1 if k.mirror else 1
    body = (f'<g id="{bid}"><path d="M-110 -40 L110 -40 Q90 0 60 4 L-70 4 Q-100 0 -110 -40z" fill="#ff8a5a"/><path d="M-110 -40 L110 -40 L104 -28 L-104 -28z" fill="#fff"/>'
            f'<path d="M-30 -40 L-80 -6 M30 -40 L80 -6" stroke="#a0603a" stroke-width="6" stroke-linecap="round"/></g>'
            f'<ellipse cx="0" cy="6" rx="120" ry="8" fill="#fff" opacity="0.3"/>')
    mid = k.id("bm")
    k.add(layer, f'<g transform="translate(0 {y})"><g id="{mid}" transform="translate({X0(k, 1250)} 0) scale({s * rdir:.2f} {s:.2f})">{body}</g></g>')
    yoyo(k, f"#{bid}", {"rotation": 3, "y": -4, "transformOrigin": "50% 100%"}, 1.2)
    k.anim(lambda st, t0, t1: st.tw(f"#{mid}", {"x": X0(k, 1250 - 40 * (t1 - t0)), "duration": t1 - t0, "ease": "none"}, t0))


def X0(k, x):
    return k.X(x)


def swan(k, x, y, s=0.8, layer="props"):
    sid = k.id("sw")
    body = (f'<g id="{sid}"><ellipse cx="0" cy="-20" rx="56" ry="26" fill="#fff"/><path d="M-50 -30 Q-74 -50 -60 -18z" fill="#fff"/>'
            f'<path d="M30 -30 Q60 -50 44 -90 Q36 -112 56 -116" stroke="#fff" stroke-width="16" fill="none" stroke-linecap="round"/>'
            f'<path d="M60 -116 l18 6 l-18 6z" fill="#ff8a1a"/><circle cx="56" cy="-118" r="3" fill="#222"/>'
            f'<ellipse cx="-6" cy="-26" rx="30" ry="14" fill="#eef2f8"/></g><ellipse cx="0" cy="4" rx="64" ry="6" fill="#fff" opacity="0.3"/>')
    k.add(layer, G(x, y, body, s, k.mirror))
    yoyo(k, f"#{sid}", {"y": -5, "rotation": 2, "transformOrigin": "50% 100%"}, 1.4, k.rnd.uniform(0, 1))


def dragonfly(k, x, y):
    if k.night or k.weather in ("rain", "snow"):
        return
    did = k.id("df")
    front(k, f'<g id="{did}" transform="translate({x:.0f} {y:.0f})"><g class="{did}w"><ellipse cx="-14" cy="-6" rx="16" ry="6" fill="#bfeaff" opacity="0.8"/>'
                   f'<ellipse cx="14" cy="-6" rx="16" ry="6" fill="#bfeaff" opacity="0.8"/></g><rect x="-3" y="-14" width="6" height="40" rx="3" fill="#2fb8a8"/><circle cy="-16" r="6" fill="#1f8f8a"/></g>')

    def f(st, t0, t1, x=x, y=y):
        st.tw(f"#{did} .{did}w", {"scaleY": 0.3, "transformOrigin": "50% 50%", "duration": 0.06, "yoyo": True, "repeat": rep(t0, t1, 0.06), "ease": "none"}, t0)
        t, j = t0, 0
        while t < t1:
            st.tw(f"#{did}", {"x": x + 120 * math.sin(j * 2.1), "y": y - 50 * math.cos(j * 1.3), "duration": 0.5, "ease": "power2.inOut"}, t)
            t += 1.1
            j += 1
    k.anim(f)


@theme("park_pond", weathers=("clear", "cloudy", "windy", "rain", "snow"), arrangements=2)
def park_pond(k):
    X = k.X
    snow = k.weather == "snow"
    if k.arr == 0:
        k.sky(horizon=720)
        k.far_hills(690)
        k.far_trees(770, ("#6abb52", "#58a846") if not snow else ("#e2eaf4", "#d4dfec"))
        k.ground(840, ("#9adc64", "#5fb63e"))
        # winding path
        pc = "#f2dcb0" if not snow else "#f4f6fa"
        k.add("ground", f'<path d="M{X(700)} 1080 Q{X(820)} 940 {X(980)} 900 Q{X(1180)} 860 {X(1300)} 840 L{X(1380)} 840 Q{X(1260)} 880 {X(1120)} 930 Q{X(980)} 990 {X(1020)} 1080z" fill="{pc}"/>')
        k.add("ground", pond_svg(k, X(230), 975, 320, 84))
        k.add("props", duck_house(X(90), 985, 0.9))
        k.add("props", reeds(k, X(520), 1000, 5) + reeds(k, X(-10), 925, 4, 0.9))
        ducks(k, X(290), 990, 300, 3, 0.95, snow, 4.5)
        if not snow:
            ripples(k, X(230), 980, 3, 80)
        kite(k, 1180, 250, "#ff5a5f", "#ffd23a", 1.0, 2000, 640)
        k.add("mid", k.tree(X(1720), 870, 1.15, "round"))
        k.add("mid", k.tree(X(120), 850, 0.85, "blossom" if not snow else "round"))
        k.add("props", bench(X(1560), 930, 1.0))
        k.add("props", lamp(k, X(1440), 920, 1.0))
        k.add("props", G(X(1880), 1000, '<rect x="-30" y="-110" width="60" height="110" rx="8" fill="#5a9a4a"/><rect x="-36" y="-118" width="72" height="14" rx="6" fill="#4a8a3a"/>'
                                         '<rect x="-18" y="-80" width="36" height="6" rx="3" fill="#fff" opacity="0.4"/>', 0.9))   # litter bin
        dragonfly(k, X(300), 860)
        front(k, k.bush(X(1860), 1100, 1.1, berries="#ff4a6a"))
    else:
        k.sky(horizon=700)
        k.far_hills(640, ["#bfe48e", "#a6d67a"] if not snow else ["#eef4fa", "#e0e8f2"])
        k.far_trees(740, ("#6abb52", "#58a846") if not snow else ("#e2eaf4", "#d4dfec"))
        k.ground(800, ("#9adc64", "#5fb63e"))
        k.add("ground", pond_svg(k, 960, 855, 1080, 58, lilies=True))
        if not snow:
            ripples(k, 960, 860, 4, 300)
        # little arched bridge on the right, its feet on two grassy banks
        bx = X(1640)
        bank = "#e8f0f8" if snow else "#7cc456"
        rail = ""
        for i in range(1, 12):
            t = i / 12
            rail += f'<rect x="{-230 + 460 * t - 4:.0f}" y="{-340 * t * (1 - t) - 58:.0f}" width="8" height="58" rx="3" fill="#a0603a"/>'
        k.add("props", G(bx, 870, f'<ellipse cx="-250" cy="10" rx="90" ry="34" fill="{bank}"/><ellipse cx="250" cy="10" rx="90" ry="34" fill="{bank}"/>'
                                   f'<path d="M-230 0 Q0 -170 230 0 L230 18 Q0 -130 -230 18z" fill="#c8794a"/>'
                                   f'<path d="M-200 18 Q0 -110 200 18z" fill="#2a6a9a" opacity="0.25"/>{rail}'
                                   f'<path d="M-230 -58 Q0 -228 230 -58" stroke="#b8703a" stroke-width="12" fill="none" stroke-linecap="round"/>'
                                   f'<path d="M-230 0 Q0 -170 230 0" stroke="#a0603a" stroke-width="8" fill="none"/>'
                                   + ('<path d="M-232 -2 Q0 -176 232 -2 L232 -12 Q0 -186 -232 -12z" fill="#fff"/><path d="M-232 -62 Q0 -234 232 -62 L232 -68 Q0 -240 -232 -68z" fill="#fff"/>' if snow else "")))
        k.add("props", willow(k, X(190), 950, 1.05))
        k.add("props", fountain(k, X(470), 880, 0.75))
        swan(k, X(900), 846, 0.6)
        swan(k, X(1010), 858, 0.45)
        ducks(k, X(1250), 868, 200, 2, 0.6, snow, 5)
        if not snow:
            rowboat(k, 846, 0.55)
        k.add("props", reeds(k, X(380), 900, 5) + reeds(k, X(1400), 905, 4))
        k.add("props", lamp(k, X(1890), 975, 0.95) + k.bush(X(1760), 990, 0.8, berries="#ff4a6a" if not snow else None))
        front(k, k.bush(X(60), 1110, 1.1))
        dragonfly(k, X(1300), 820)
    k.butterflies(2)
    if k.night:
        k.fireflies(12)


# ============================================================================================ playground
def swing_set(k, x, base, s=1.0, col="#ff5a5f", bar="#ffbf00"):
    sw = [k.id("sw"), k.id("sw")]
    legs = (f'<path d="M-250 0 L-200 -400 L-150 0 M250 0 L200 -400 L150 0" stroke="{col}" stroke-width="20" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
            f'<rect x="-228" y="-416" width="456" height="26" rx="13" fill="{bar}"/>'
            + ('<rect x="-228" y="-426" width="456" height="14" rx="7" fill="#fff"/>' if k.weather == "snow" else ""))
    seats = ""
    for i, dx in enumerate((-90, 90)):
        c = ("#1f8fff", "#2fb84a")[i]
        seats += (f'<g transform="translate({dx} -402)"><g id="{sw[i]}"><path d="M-36 0 L-36 300 M36 0 L36 300" stroke="#9aa0b0" stroke-width="5" stroke-dasharray="10 4"/>'
                  f'<rect x="-50" y="296" width="100" height="20" rx="8" fill="{c}"/></g></g>')
    for i in range(2):
        swing(k, f"#{sw[i]}", 16 if i == 0 else 10, 1.2 if i == 0 else 1.4, "0 0", i * 0.5)
    return G(x, base, legs + seats + shadow(260, 0, 0.1), s)


def slide(k, x, base, s=1.0, flip=False, col="#ffbf00"):
    """tower with a little roof + ladder on the left, slide going down to the right"""
    snow = k.weather == "snow"
    body = (f'<path d="M-120 0 L-120 -300 M-20 0 L-20 -300" stroke="#1f8fff" stroke-width="16" stroke-linecap="round"/>'
            + "".join(f'<rect x="-120" y="{-40 - i * 52}" width="100" height="10" rx="5" fill="#1f8fff"/>' for i in range(5))
            + f'<rect x="-140" y="-312" width="140" height="22" rx="8" fill="#ff5a5f"/>'
            f'<path d="M-130 -312 L-130 -420 M-10 -312 L-10 -420" stroke="#ff5a5f" stroke-width="10"/>'
            f'<path d="M-160 -414 L-70 -480 L20 -414z" fill="#2fb84a"/>'
            + ('<path d="M-162 -414 L-70 -484 L22 -414 L0 -420 L-70 -462 L-140 -420z" fill="#fff"/>' if snow else "")
            + f'<path d="M0 -300 Q120 -280 190 -150 Q250 -30 330 -24 L330 0 Q230 0 170 -120 Q110 -250 0 -270z" fill="{col}"/>'
            f'<path d="M0 -306 Q120 -286 190 -156 Q250 -36 330 -30" stroke="{mix(col, "#ff5a00", 0.4)}" stroke-width="10" fill="none" stroke-linecap="round"/>'
            + shadow(220, 0, 0.1))
    pennant(k, x + (-70 if not flip else 70) * s, base - 480 * s, "#ffbf00", s * 0.8, "props")
    return G(x, base, body, s, flip)


def spring_rider(k, x, base, s=1.0, col="#ffd23a", flip=False):
    rid = k.id("sr")
    spring = "".join(f'<path d="M-16 {-i * 14} L16 {-i * 14 - 7}" stroke="#9aa0b0" stroke-width="6" stroke-linecap="round"/>' for i in range(6))
    duck = (f'<g id="{rid}"><g transform="translate(0 -84)"><ellipse cx="0" cy="-30" rx="62" ry="38" fill="{col}"/><path d="M-56 -40 L-86 -66 L-62 -20z" fill="{col}"/>'
            f'<circle cx="44" cy="-84" r="30" fill="{col}"/><path d="M70 -84 l28 6 l-28 10z" fill="#ff8a1a"/><circle cx="52" cy="-92" r="5" fill="#222"/>'
            f'<rect x="-22" y="-74" width="34" height="10" rx="5" fill="#ff5a5f"/><path d="M30 -116 v-14 M40 -116 v-14" stroke="#ff5a5f" stroke-width="8" stroke-linecap="round"/></g></g>')
    swing(k, f"#{rid}", 9, 0.8, "0 -84", k.rnd.uniform(0, 0.5))
    return G(x, base, f'<ellipse cx="0" cy="0" rx="40" ry="10" fill="#8a90a0"/>{spring}{duck}', s, flip)


def seesaw(k, x, base, s=1.0):
    sid = k.id("ss")
    body = (f'<path d="M-40 0 L0 -70 L40 0z" fill="#a259ff"/><circle cy="-70" r="12" fill="#7a3adf"/>'
            f'<g id="{sid}"><rect x="-300" y="-92" width="600" height="22" rx="11" fill="#ffbf00"/>'
            f'<rect x="-286" y="-150" width="40" height="58" rx="12" fill="#ff5a5f"/><path d="M-260 -136 h-30" stroke="#5a5a6a" stroke-width="8" stroke-linecap="round"/>'
            f'<rect x="246" y="-150" width="40" height="58" rx="12" fill="#1f8fff"/><path d="M260 -136 h30" stroke="#5a5a6a" stroke-width="8" stroke-linecap="round"/></g>'
            + shadow(300, 0, 0.1))
    swing(k, f"#{sid}", 12, 1.5, "0 -80")
    return G(x, base, body, s)


def sandpit(k, x, base, s=1.0):
    snow = k.weather == "snow"
    return G(x, base, f'<rect x="-190" y="-50" width="380" height="60" rx="18" fill="#c8794a"/><ellipse cx="0" cy="-44" rx="176" ry="26" fill="{"#ffffff" if snow else "#ffe0a0"}"/>'
                      f'<path d="M-80 -60 Q-60 -90 -30 -60z" fill="{"#f0f4fa" if snow else "#f8d088"}"/>'
                      f'<path d="M40 -46 L80 -46 L74 -96 L46 -96z" fill="#ff5a5f"/><path d="M46 -96 Q60 -118 74 -96" stroke="#ff5a5f" stroke-width="4" fill="none"/>'
                      f'<path d="M110 -40 L150 -110" stroke="#1f8fff" stroke-width="7" stroke-linecap="round"/><path d="M98 -44 l18 -4 l-6 16z" fill="#1f8fff"/>', s)


def climb_tower(k, x, base, s=1.0, flip=False):
    """two-level climbing tower with a roof, net on one side and a curly tube slide on the other"""
    snow = k.weather == "snow"
    tube = (f'<path d="M80 -250 Q240 -250 230 -160 Q220 -90 120 -100 Q30 -110 60 -40 Q80 0 200 -6" stroke="#ff5a5f" stroke-width="62" fill="none" stroke-linecap="round"/>'
            f'<path d="M80 -250 Q240 -250 230 -160 Q220 -90 120 -100 Q30 -110 60 -40 Q80 0 200 -6" stroke="#ff8a8a" stroke-width="16" fill="none" stroke-linecap="round" transform="translate(-4 -14)"/>')
    body = (tube +
            f'<path d="M-90 0 V-430 M70 0 V-430" stroke="#2fb84a" stroke-width="18" stroke-linecap="round"/>'
            f'<rect x="-100" y="-260" width="180" height="20" rx="8" fill="#ffbf00"/><rect x="-100" y="-120" width="180" height="16" rx="8" fill="#ffbf00"/>'
            f'<rect x="-90" y="-240" width="160" height="70" fill="#1f8fff" opacity="0.85"/><circle cx="-10" cy="-205" r="22" fill="#cfeeff"/>'
            f'<path d="M-130 -420 L-10 -520 L110 -420z" fill="#ff5a5f"/><path d="M-130 -420 L110 -420" stroke="#e8423a" stroke-width="10" stroke-linecap="round"/>'
            + ('<path d="M-132 -420 L-10 -524 L112 -420 L80 -428 L-10 -500 L-100 -428z" fill="#fff"/>' if snow else "")
            + "".join(f'<path d="M-90 {-250 + i * 50} L-230 -10" stroke="#d8a860" stroke-width="5"/>' for i in range(0, 5))
            + "".join(f'<path d="M{-90 - j * 28} {-250 + j * 48:.0f} L{-90 - j * 28} 0" stroke="#d8a860" stroke-width="4"/>' for j in range(1, 5))
            + shadow(220, 0, 0.1))
    pennant(k, x + (-10 if not flip else 10) * s, base - 520 * s, "#ffbf00", s, "props")
    return G(x, base, body, s, flip)


@theme("playground", weathers=("clear", "cloudy", "windy", "snow"), arrangements=2)
def playground(k):
    X = k.X
    snow = k.weather == "snow"
    if k.arr == 0:
        sky(k, 740, 1000, 170)
        k.far_hills(690)
        k.far_trees(780, ("#6abb52", "#58a846") if not snow else ("#e2eaf4", "#d4dfec"))
        k.ground(840, ("#a6e070", "#6cbe44"))
        k.add("ground", f'<ellipse cx="960" cy="1000" rx="560" ry="90" fill="{"#ffffff" if snow else "#f2d6a0"}" opacity="0.8"/>')
        k.add("mid", k.fence(790, 0, 1920))
        k.add("mid", k.tree(X(1860), 830, 0.9, "round") + k.tree(X(60), 820, 0.8, "autumn" if not snow else "round"))
        k.add("props", swing_set(k, X(260), 950, 0.95))
        k.add("props", slide(k, X(1640), 950, 1.0, k.mirror))
        k.add("props", spring_rider(k, X(1450), 1010, 0.9, "#ffd23a", k.mirror))
        k.add("props", sandpit(k, X(200), 1070, 1.0))
        front(k, k.bush(X(1880), 1100, 1.0, berries="#ff4a6a"))
        if not snow:
            balloon(k, X(470), 560, "#ff7ac6", 0.8, 300, "props")
    else:
        sky(k, 740, 600, 180)
        k.far_hills(680, ["#c0e49a", "#a8d888"] if not snow else ["#eef4fa", "#e0e8f2"])
        far_town(k, 790)
        k.ground(830, ("#a6e070", "#6cbe44"))
        if not snow:
            sid = k.id("sf")
            k.defs_add(grad(sid, ["#8fd0f4", "#6ab8e8"]))
            k.add("ground", f'<rect x="80" y="880" width="1760" height="260" rx="60" fill="#fff" opacity="0.7"/><rect x="96" y="894" width="1728" height="240" rx="50" fill="url(#{sid})"/>'
                            + "".join(f'<circle cx="{k.rnd.uniform(130, 1790):.0f}" cy="{k.rnd.uniform(910, 1070):.0f}" r="{k.rnd.uniform(3, 6):.0f}" fill="#fff" opacity="0.35"/>' for _ in range(60)))
        k.add("mid", k.fence(800, 0, 1920, "#ffe6b8", "#e6c898"))
        k.add("props", climb_tower(k, X(300), 950, 1.0, k.mirror))
        occlude(k, X(300) - 240, X(300) + 240, 450)
        k.add("props", seesaw(k, X(1660), 950, 0.85))
        k.add("props", spring_rider(k, X(1480), 1050, 0.8, "#ff9ad0", not k.mirror))
        if not snow:
            k.add("props", G(X(1830), 1060, '<circle r="34" fill="#ff5a5f"/><path d="M-34 0 Q0 -24 34 0 M-34 0 Q0 24 34 0" stroke="#fff" stroke-width="6" fill="none"/>', 1.0))
        else:   # a little snowman
            k.add("props", G(X(1840), 1060, '<circle cy="-40" r="44" fill="#fff"/><circle cy="-110" r="30" fill="#fff"/><circle cx="-8" cy="-116" r="4" fill="#222"/>'
                                             '<circle cx="8" cy="-116" r="4" fill="#222"/><path d="M0 -108 l20 4 l-20 4z" fill="#ff8a1a"/><path d="M-30 -86 Q0 -74 30 -86" stroke="#ff5a5f" stroke-width="10" fill="none"/>', 1.0))
        kite(k, 1180, 210, "#1f8fff", "#ffd23a", 0.9, 1990, 620)
    k.butterflies(2)
    if k.night:
        k.add("props", lamp(k, X(560 if k.arr == 0 else 1420), 880, 0.9))
        k.fireflies(10)


# ============================================================================================ zoo
def giraffe(k, x, base, s=1.0, flip=False):
    nid, tid = k.id("gf"), k.id("gf")
    spots = "".join(f'<path d="M{sx} {sy} q10 -12 22 -2 q8 12 -4 20 q-14 4 -18 -18z" fill="#d8883a"/>' for sx, sy in ((-80, -250), (-40, -270), (0, -246), (40, -262), (-56, -220), (20, -220), (60, -236)))
    nspots = "".join(f'<circle cx="{60 + i * 18}" cy="{-300 - i * 52}" r="9" fill="#d8883a"/>' for i in range(6))
    body = (f'<path d="M-90 -200 L-96 0 M-50 -200 L-44 0 M50 -200 L46 0 M80 -200 L90 0" stroke="#f4c45a" stroke-width="22" stroke-linecap="round"/>'
            f'<path d="M-96 -6 h0 M-44 -6 h0 M46 -6 h0 M90 -6 h0" stroke="#8a5a34" stroke-width="24" stroke-linecap="round"/>'
            f'<g id="{tid}"><path d="M-110 -250 Q-150 -220 -140 -150" stroke="#f4c45a" stroke-width="8" fill="none"/><ellipse cx="-140" cy="-140" rx="8" ry="16" fill="#8a5a34"/></g>'
            f'<ellipse cx="0" cy="-246" rx="120" ry="62" fill="#f4c45a"/>{spots}'
            f'<g id="{nid}"><path d="M40 -280 L120 -600 L170 -590 L110 -250z" fill="#f4c45a"/>{nspots}'
            f'<path d="M66 -300 L126 -590" stroke="#c8783a" stroke-width="10" stroke-linecap="round"/>'
            f'<g transform="translate(150 -620)"><ellipse cx="20" cy="0" rx="60" ry="34" fill="#f4c45a" transform="rotate(20)"/><ellipse cx="62" cy="18" rx="22" ry="18" fill="#f8d890"/>'
            f'<path d="M-10 -30 v-34 M14 -30 v-34" stroke="#c8783a" stroke-width="8" stroke-linecap="round"/><circle cx="-10" cy="-66" r="9" fill="#8a5a34"/><circle cx="14" cy="-66" r="9" fill="#8a5a34"/>'
            f'<ellipse cx="-26" cy="-14" rx="18" ry="8" fill="#f4c45a" transform="rotate(-30 -26 -14)"/><circle cx="24" cy="-10" r="6" fill="#222"/><circle cx="26" cy="-12" r="2" fill="#fff"/>'
            f'<path d="M58 30 q10 6 18 0" stroke="#8a5a34" stroke-width="3" fill="none"/></g></g>' + shadow(140, 0, 0.12))
    swing(k, f"#{nid}", 4, 2.2, "80 -270")
    swing(k, f"#{tid}", 14, 0.7, "-110 -250")
    return G(x, base, body, s, flip)


def elephant(k, x, base, s=1.0, flip=False):
    eid, trid, hid = k.id("el"), k.id("el"), k.id("el")
    col, dk = "#a8b4c8", "#8e9ab0"
    body = (f'<path d="M-130 -60 L-130 0 M-60 -60 L-60 0 M60 -60 L60 0 M120 -60 L120 0" stroke="{dk}" stroke-width="54" stroke-linecap="round"/>'
            f'<ellipse cx="0" cy="-150" rx="170" ry="120" fill="{col}"/><path d="M-168 -160 Q-200 -140 -190 -100" stroke="{dk}" stroke-width="8" fill="none"/>'
            f'<g id="{hid}"><circle cx="160" cy="-190" r="90" fill="{col}"/>'
            f'<g id="{trid}"><path d="M220 -170 Q270 -120 250 -40 Q244 -10 270 -6" stroke="{col}" stroke-width="44" fill="none" stroke-linecap="round"/>'
            f'<path d="M226 -150 l20 6 M240 -110 l20 4 M246 -70 l20 0" stroke="{dk}" stroke-width="4" stroke-linecap="round"/></g>'
            f'<path d="M210 -140 Q230 -126 236 -104" stroke="#fffdf4" stroke-width="12" fill="none" stroke-linecap="round"/>'
            f'<circle cx="190" cy="-214" r="9" fill="#222"/><circle cx="193" cy="-217" r="3" fill="#fff"/><ellipse cx="200" cy="-180" rx="14" ry="8" fill="#ff9ab0" opacity="0.5"/>'
            f'<g id="{eid}"><path d="M120 -240 Q40 -260 40 -170 Q40 -90 130 -110z" fill="{dk}"/><path d="M110 -220 Q60 -230 62 -170 Q64 -124 116 -130z" fill="#ffb0c0" opacity="0.5"/></g></g>'
            + shadow(200, 0, 0.12))
    swing(k, f"#{trid}", 8, 1.3, "220 -170")
    yoyo(k, f"#{eid}", {"scaleX": 0.75, "svgOrigin": "120 -180"}, 0.6)
    swing(k, f"#{hid}", 2, 2.4, "100 -150")
    return G(x, base, body, s, flip)


def penguin(k, x, base, s=1.0, flip=False, delay=0.0):
    pid = k.id("pg")
    body = (f'<g id="{pid}"><ellipse cx="0" cy="-70" rx="46" ry="70" fill="#2a2f4a"/><ellipse cx="6" cy="-60" rx="32" ry="54" fill="#fff"/>'
            f'<circle cx="4" cy="-128" r="34" fill="#2a2f4a"/><ellipse cx="12" cy="-124" rx="20" ry="18" fill="#fff"/>'
            f'<circle cx="16" cy="-128" r="5" fill="#222"/><path d="M28 -120 l20 6 l-20 6z" fill="#ff9a2a"/>'
            f'<path d="M-40 -90 Q-66 -50 -50 -30" stroke="#2a2f4a" stroke-width="16" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="-14" cy="-2" rx="16" ry="7" fill="#ff9a2a"/><ellipse cx="18" cy="-2" rx="16" ry="7" fill="#ff9a2a"/></g>')
    swing(k, f"#{pid}", 7, 0.45, "0 0", delay)
    return G(x, base, body, s, flip)


def lion(k, x, base, s=1.0, flip=False):
    hid, tid = k.id("ln"), k.id("ln")
    mane = "".join(f'<circle cx="{70 + 62 * math.cos(a):.0f}" cy="{-150 + 62 * math.sin(a):.0f}" r="34" fill="#d8742a"/>' for a in [i * math.pi / 5 for i in range(10)])
    body = (f'<g id="{tid}"><path d="M-140 -60 Q-220 -60 -230 -130" stroke="#f0b04a" stroke-width="12" fill="none" stroke-linecap="round"/><circle cx="-230" cy="-136" r="16" fill="#d8742a"/></g>'
            f'<ellipse cx="-40" cy="-60" rx="130" ry="56" fill="#f0b04a"/><ellipse cx="40" cy="-14" rx="60" ry="16" fill="#f0b04a"/><ellipse cx="-110" cy="-12" rx="50" ry="14" fill="#f0b04a"/>'
            f'<g id="{hid}">{mane}<circle cx="70" cy="-150" r="56" fill="#f6c05a"/><circle cx="34" cy="-196" r="14" fill="#f6c05a"/><circle cx="106" cy="-196" r="14" fill="#f6c05a"/>'
            f'<circle cx="52" cy="-160" r="6" fill="#222"/><circle cx="90" cy="-160" r="6" fill="#222"/><ellipse cx="71" cy="-136" rx="14" ry="10" fill="#8a4a2a"/>'
            f'<path d="M58 -118 q13 10 26 0" stroke="#8a4a2a" stroke-width="4" fill="none" stroke-linecap="round"/></g>')
    swing(k, f"#{tid}", 12, 0.9, "-140 -60")
    swing(k, f"#{hid}", 5, 2.0, "40 -110")
    return G(x, base, body, s, flip)


def monkey(k, x, y, s=1.0):
    mid = k.id("mk")
    body = (f'<g id="{mid}"><path d="M0 0 Q-6 50 0 90" stroke="#a0603a" stroke-width="14" fill="none" stroke-linecap="round"/><circle cx="0" cy="-6" r="10" fill="#a0603a"/>'
            f'<ellipse cx="6" cy="130" rx="34" ry="44" fill="#a0603a"/><ellipse cx="10" cy="140" rx="20" ry="28" fill="#f0c890"/>'
            f'<circle cx="0" cy="84" r="34" fill="#a0603a"/><circle cx="-30" cy="80" r="13" fill="#f0c890"/><circle cx="30" cy="80" r="13" fill="#f0c890"/>'
            f'<ellipse cx="0" cy="92" rx="24" ry="20" fill="#f0c890"/><circle cx="-9" cy="84" r="4" fill="#222"/><circle cx="9" cy="84" r="4" fill="#222"/>'
            f'<path d="M-8 100 q8 6 16 0" stroke="#6a3a1a" stroke-width="3" fill="none"/>'
            f'<path d="M-20 160 Q-30 196 -16 210 M30 160 Q40 190 30 206" stroke="#a0603a" stroke-width="13" fill="none" stroke-linecap="round"/>'
            f'<path d="M36 150 Q90 160 80 110 Q72 84 92 80" stroke="#a0603a" stroke-width="7" fill="none" stroke-linecap="round"/></g>')
    swing(k, f"#{mid}", 16, 1.1, "0 0")
    return G(x, y, body, s)


def acacia(k, x, base, s=1.0):
    gid = k.id("ac")
    k.sway(gid, 1.2, "0 -300")
    return G(x, base, f'<path d="M-16 0 Q-10 -160 -60 -280 M0 -150 Q30 -230 80 -290" stroke="#8a5a34" stroke-width="26" fill="none" stroke-linecap="round"/>'
                      f'<g id="{gid}"><ellipse cx="0" cy="-310" rx="230" ry="56" fill="#6ab84a"/><ellipse cx="-60" cy="-340" rx="150" ry="44" fill="#7cc85a"/>'
                      f'<ellipse cx="90" cy="-326" rx="120" ry="40" fill="#5aa840"/></g>', s)


def rail_fence(x0, x1, y, col="#c8945a"):
    out = f'<rect x="{x0:.0f}" y="{y - 70}" width="{x1 - x0:.0f}" height="14" rx="7" fill="{col}"/><rect x="{x0:.0f}" y="{y - 34}" width="{x1 - x0:.0f}" height="14" rx="7" fill="{col}"/>'
    for x in range(int(x0), int(x1) + 1, 110):
        out += f'<rect x="{x - 9}" y="{y - 90}" width="18" height="96" rx="6" fill="{mix(col, "#000000", 0.15)}"/>'
    return out


def rock(x, base, w, h, col="#b8b0a8"):
    return (f'<path d="M{x - w / 2:.0f} {base} Q{x - w / 2:.0f} {base - h:.0f} {x - w * 0.1:.0f} {base - h:.0f} Q{x + w / 2:.0f} {base - h * 1.05:.0f} {x + w / 2:.0f} {base}z" fill="{col}"/>'
            f'<path d="M{x - w * 0.3:.0f} {base - h * 0.75:.0f} Q{x:.0f} {base - h * 0.95:.0f} {x + w * 0.2:.0f} {base - h * 0.85:.0f}" stroke="#fff" stroke-width="8" fill="none" opacity="0.3" stroke-linecap="round"/>')


def parrot(k, y, dir=1, dur=9.0, gap=5.0, s=1.0):
    if k.night or k.weather == "rain":
        return
    wc = k.id("pw")
    body = (f'<path d="M-40 -6 L-90 10 L-86 0 L-96 -4 L-44 -16z" fill="#1f8fff"/><ellipse cx="0" cy="-10" rx="44" ry="22" fill="#ff4a4a"/>'
            f'<circle cx="38" cy="-26" r="20" fill="#ff4a4a"/><circle cx="44" cy="-30" r="8" fill="#fff"/><circle cx="46" cy="-30" r="4" fill="#222"/>'
            f'<path d="M56 -28 Q76 -24 62 -6 Q58 -16 52 -18z" fill="#ffd23a"/>'
            f'<g class="{wc}"><path d="M-10 -14 Q-20 -80 30 -96 Q20 -50 18 -14z" fill="#ffd23a"/><path d="M0 -20 Q-4 -64 26 -82 Q16 -50 14 -20z" fill="#2fb84a"/></g>')
    mover(k, body, y, dir, dur, gap, layer="sky", s=s)
    k.anim(lambda st, t0, t1: st.tw(f".{wc}", {"scaleY": -0.7, "transformOrigin": "50% 100%", "duration": 0.18, "yoyo": True, "repeat": rep(t0, t1, 0.18), "ease": "sine.inOut"}, t0))


@theme("zoo", weathers=("clear", "cloudy", "windy", "rain"), arrangements=2)
def zoo(k):
    X = k.X
    if k.arr == 0:
        sky(k, 740)
        k.far_hills(680, ["#d8e6a0", "#c4da88"])
        k.far_trees(780, ("#7abb52", "#68a846"))
        k.ground(840, ("#c8e07a", "#8cc04e"), flowers=False)
        k.add("ground", '<path d="M0 1080 L0 960 Q500 900 960 905 Q1420 900 1920 960 L1920 1080z" fill="#f2dcb0"/>')
        # giraffe paddock
        k.add("mid", acacia(k, X(110), 860, 1.0))
        k.add("props", giraffe(k, X(300), 890, 0.85, k.mirror))
        k.add("props", rail_fence(left(k, -20, 560), left(k, -20, 560) + 560, 930))
        # elephant with a little pool
        k.add("props", f'<ellipse cx="{X(1440)}" cy="900" rx="120" ry="26" fill="#5ab8e8"/><ellipse cx="{X(1410)}" cy="894" rx="50" ry="6" fill="#fff" opacity="0.4"/>')
        k.add("props", rock(X(1880), 880, 220, 150) + elephant(k, X(1690), 900, 0.85, not k.mirror))
        k.add("props", rail_fence(left(k, 1400, 520), left(k, 1400, 520) + 520, 940))
        ripples(k, X(1440), 900, 2, 40)
        parrot(k, 300, 1, 8.0, 4.0, 0.9)
        front(k, k.bush(X(60), 1100, 1.0) + k.bush(X(1880), 1110, 1.0, berries="#ff4a6a"))
    else:
        sky(k, 740, 980, 170)
        k.far_mountains(680, ("#b4cce0", "#9cbad4"), snowcap=False)
        k.far_trees(790, ("#6abb52", "#58a846"))
        k.ground(840, ("#b8e070", "#7cc04a"), flowers=True)
        k.add("ground", '<path d="M560 1080 Q700 930 960 900 Q1220 930 1360 1080z" fill="#f2dcb0"/>')
        # penguin pool on the left
        px = X(260)
        k.add("props", f'<ellipse cx="{px}" cy="930" rx="300" ry="70" fill="#d8e8f8"/><ellipse cx="{px}" cy="930" rx="270" ry="54" fill="#5ab8e8"/>'
                       f'<ellipse cx="{px - 80}" cy="916" rx="90" ry="8" fill="#fff" opacity="0.4"/>'
                       + rock(X(120), 920, 200, 110, "#e8f2fc") + rock(X(400), 930, 150, 70, "#dce8f6"))
        k.add("props", penguin(k, X(90), 860, 0.75, False, 0.0) + penguin(k, X(160), 870, 0.65, True, 0.2) + penguin(k, X(400), 890, 0.6, False, 0.3))
        sid = k.id("pw")
        k.add("props", f'<g transform="translate({X(280)} 940)"><g id="{sid}"><ellipse cx="0" cy="-6" rx="34" ry="12" fill="#2a2f4a"/><circle cx="{30 if not k.mirror else -30}" cy="-12" r="12" fill="#2a2f4a"/></g></g>')
        k.anim(lambda st, t0, t1: st.tw(f"#{sid}", {"x": 120 if not k.mirror else -120, "duration": 2.2, "yoyo": True, "repeat": rep(t0, t1, 2.2), "ease": "sine.inOut"}, t0))
        ripples(k, px, 935, 2, 80)
        k.add("props", rail_fence(left(k, -20, 580), left(k, -20, 580) + 580, 1000, "#a8b4c8"))
        # lion rock + monkey tree on the right
        k.add("mid", k.tree(X(1830), 860, 1.1, "round"))
        bx = X(1830) + (-150 if not k.mirror else 150)
        bx = X(1830) + (-130 if not k.mirror else 130)
        k.add("mid", f'<path d="M{X(1830)} 600 Q{(X(1830) + bx) / 2:.0f} 540 {bx:.0f} 570" stroke="#8a5a34" stroke-width="22" fill="none" stroke-linecap="round"/>')
        k.add("mid", monkey(k, bx, 570, 0.8))
        k.add("props", rock(X(1530), 960, 340, 170, "#c8b8a0") + lion(k, X(1560), 800, 0.8, not k.mirror))
        parrot(k, 240, -1, 9.0, 5.0, 0.8)
        front(k, k.bush(X(1880), 1110, 1.0, berries="#ff4a6a"))
    k.butterflies(2)
    if k.night:
        k.add("props", lamp(k, X(1420), 940, 0.9) if k.arr == 0 else lamp(k, X(500), 940, 0.9))
        k.fireflies(10)


# ============================================================================================ school
def bell_tower(k, cx, top, w=120):
    """small open bell tower sitting on a roof at (cx, top); the bell swings"""
    bid = k.id("bel")
    snow = k.weather == "snow"
    out = (f'<rect x="{cx - w / 2:.0f}" y="{top - 130:.0f}" width="{w}" height="130" fill="#fff4e4"/>'
           f'<path d="M{cx - w / 2 + 16:.0f} {top - 10:.0f} V{top - 100:.0f} Q{cx:.0f} {top - 140:.0f} {cx + w / 2 - 16:.0f} {top - 100:.0f} V{top - 10:.0f}z" fill="#5a4a6a"/>'
           f'<g id="{bid}"><path d="M{cx:.0f} {top - 110:.0f} v14" stroke="#8a6a3a" stroke-width="5"/>'
           f'<path d="M{cx - 26:.0f} {top - 40:.0f} Q{cx - 26:.0f} {top - 98:.0f} {cx:.0f} {top - 98:.0f} Q{cx + 26:.0f} {top - 98:.0f} {cx + 26:.0f} {top - 40:.0f}z" fill="#ffc83a"/>'
           f'<circle cx="{cx:.0f}" cy="{top - 36:.0f}" r="8" fill="#e8a020"/></g>'
           f'<path d="M{cx - w / 2 - 20:.0f} {top - 126:.0f} L{cx:.0f} {top - 210:.0f} L{cx + w / 2 + 20:.0f} {top - 126:.0f}z" fill="#e8574f"/>'
           + (f'<path d="M{cx - w / 2 - 22:.0f} {top - 126:.0f} L{cx:.0f} {top - 214:.0f} L{cx + w / 2 + 22:.0f} {top - 126:.0f} L{cx + w / 2:.0f} {top - 134:.0f} L{cx:.0f} {top - 190:.0f} L{cx - w / 2:.0f} {top - 134:.0f}z" fill="#fff"/>' if snow else ""))
    swing(k, f"#{bid}", 16, 0.8, f"{cx:.0f} {top - 106:.0f}")
    return out


def school_building(k, x, base, w, h=300, wall="#ffd8a8", roof="#e8574f"):
    """x = left edge (theme coords). Two storeys, a taller middle with clock + bell tower, ABC blocks over the door"""
    xl = left(k, x, w)
    cx = xl + w / 2
    snow = k.weather == "snow"
    top = base - h
    occlude(k, xl, xl + w, top - 280)
    out = (f'<rect x="{xl:.0f}" y="{top:.0f}" width="{w}" height="{h}" fill="{wall}"/>'
           f'<rect x="{xl - 14:.0f}" y="{top - 22:.0f}" width="{w + 28}" height="28" rx="10" fill="{roof}"/>' + (snowcap(xl - 14, top - 22, w + 28) if snow else ""))
    mw = 200
    out += (f'<rect x="{cx - mw / 2:.0f}" y="{top - 80:.0f}" width="{mw}" height="{h + 80}" fill="{mix(wall, "#ff8a5a", 0.25)}"/>'
            f'<path d="M{cx - mw / 2 - 20:.0f} {top - 70:.0f} L{cx:.0f} {top - 150:.0f} L{cx + mw / 2 + 20:.0f} {top - 70:.0f}z" fill="{roof}"/>'
            + (f'<path d="M{cx - mw / 2 - 22:.0f} {top - 70:.0f} L{cx:.0f} {top - 154:.0f} L{cx + mw / 2 + 22:.0f} {top - 70:.0f} L{cx + mw / 2:.0f} {top - 78:.0f} L{cx:.0f} {top - 130:.0f} L{cx - mw / 2:.0f} {top - 78:.0f}z" fill="#fff"/>' if snow else "")
            + bell_tower(k, cx, top - 136, 110) + clock(k, cx, top - 10, 42, "#fff"))
    # windows left and right of the middle
    cols = ["#ff5a5f", "#1f8fff", "#2fb84a", "#ffbf00"]
    i = 0
    for side in (-1, 1):
        x0 = cx + side * (mw / 2 + 20)
        x1 = xl + (20 if side < 0 else w - 20)
        a, b = min(x0, x1), max(x0, x1)
        n = max(1, int((b - a) / 90))
        gx = (b - a - n * 60) / (n + 1)
        for r in range(2):
            for c in range(n):
                out += window(k, a + gx + c * (60 + gx), top + 40 + r * 130, 60, 74, lit=k.rnd.random() < 0.6, frame=cols[i % 4])
                i += 1
    # door + ABC blocks
    out += (f'<rect x="{cx - 56:.0f}" y="{base - 150:.0f}" width="112" height="150" rx="16" fill="#1f8fff"/><path d="M{cx:.0f} {base - 150:.0f} V{base}" stroke="#1670cc" stroke-width="6"/>'
            f'<rect x="{cx - 44:.0f}" y="{base - 134:.0f}" width="36" height="50" rx="8" fill="{GLOW if k.night else "#cfeeff"}"/><rect x="{cx + 8:.0f}" y="{base - 134:.0f}" width="36" height="50" rx="8" fill="{GLOW if k.night else "#cfeeff"}"/>'
            f'<rect x="{cx - 80:.0f}" y="{base - 10:.0f}" width="160" height="16" rx="6" fill="#d8ccc0"/>')
    for j, (ch, c) in enumerate((("A", "#ff5a5f"), ("B", "#2fb84a"), ("C", "#1f8fff"))):
        bx = cx - 72 + j * 52
        out += (f'<rect x="{bx:.0f}" y="{base - 212:.0f}" width="44" height="44" rx="8" fill="{c}"/>'
                f'<text x="{bx + 22:.0f}" y="{base - 177:.0f}" text-anchor="middle" font-family="Fredoka,Rounded,sans-serif" font-weight="700" font-size="32" fill="#fff">{ch}</text>')
    pennant(k, cx, top - 346, "#ff5a5f", 0.8, "mid") if False else None
    return out


def hopscotch(x, y, s=1.0, col="#ffffff"):
    """chalk hopscotch seen from the side: squashed squares going back, singles and doubles, plus a chalk sun"""
    out = ""
    rows = [(0,), (0,), (-1, 1), (0,), (-1, 1), (0,)]
    n = 1
    for r, cells in enumerate(rows):
        h = 34 - r * 3
        w = 74 - r * 4
        yy = -sum(34 - i * 3 for i in range(r))
        for c in cells:
            cx = c * w / 2
            out += (f'<path d="M{cx - w / 2:.0f} {yy:.0f} L{cx + w / 2:.0f} {yy:.0f} L{cx + w / 2 - 3:.0f} {yy - h:.0f} L{cx - w / 2 + 3:.0f} {yy - h:.0f}z" fill="none" stroke="{col}" stroke-width="5" stroke-linejoin="round" opacity="0.85"/>'
                    f'<text x="{cx:.0f}" y="{yy - h * 0.25:.0f}" text-anchor="middle" font-family="Fredoka,Rounded,sans-serif" font-weight="700" font-size="{h * 0.7:.0f}" fill="{col}" opacity="0.8" transform="translate(0 0)">{n}</text>')
            n += 1
    out += (f'<g transform="translate(150 -60)" opacity="0.8"><ellipse rx="34" ry="18" fill="none" stroke="#ffd23a" stroke-width="5"/>'
            + "".join(f'<path d="M{44 * math.cos(a):.0f} {24 * math.sin(a):.0f} L{60 * math.cos(a):.0f} {33 * math.sin(a):.0f}" stroke="#ffd23a" stroke-width="5" stroke-linecap="round"/>' for a in [i * math.pi / 4 for i in range(8)])
            + '</g>')
    return f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">{out}</g>'


def paper_plane(k, y, dir=1, dur=7.0, gap=4.0):
    if k.weather in ("rain", "snow"):
        return
    body = ('<path d="M40 0 L-40 -24 L-20 0 L-40 14z" fill="#ffffff"/><path d="M40 0 L-20 0 L-40 14z" fill="#d8e4f4"/>'
            '<path d="M40 0 L-40 -24 L-26 -2z" fill="#eef4fc"/>')
    pid = k.id("pp")
    mover(k, f'<g id="{pid}">{body}</g>', y, dir, dur, gap, layer="sky", s=1.2)
    yoyo(k, f"#{pid}", {"y": -60, "rotation": -8, "transformOrigin": "50% 50%"}, dur / 4)


def school_bus_parked(k, x, base, s=1.0, flip=False):
    wc = k.id("wh")
    lid = k.id("sl")
    arm = k.id("sa")
    body = bus_svg("#ffc21e", wc, "#1f1f2f", school=True)
    body += (f'<g id="{lid}"><circle cx="-236" cy="-188" r="9" fill="#ff5a3a"/><circle cx="236" cy="-188" r="9" fill="#ff5a3a"/></g>'
             f'<g id="{arm}"><rect x="-262" y="-122" width="12" height="10" fill="#5a5a6a"/>'
             f'<path d="M-268 -150 l16 -16 h22 l16 16 v22 l-16 16 h-22 l-16 -16z" fill="#ff3b3b" transform="translate(-30 30)"/></g>')
    if k.night:
        k.add("lights", G(x, base, f'<circle cx="-236" cy="-188" r="26" fill="{glow(k, "#ff7a5a")}"/><circle cx="236" cy="-188" r="26" fill="{glow(k, "#ff7a5a")}"/>', s, flip))
    blink(k, f"#{lid}", 0.5)
    swing(k, f"#{arm}", 0, 1.6, "-256 -118", 0, a0=-80)
    return G(x, base, body, s, flip)


def blink(k, sel, d, lo=0.15, delay=0.0):
    def f(st, t0, t1):
        st.tw(sel, {"opacity": lo, "duration": 0.05, "repeat": rep(t0, t1, d), "yoyo": True, "repeatDelay": d - 0.05, "ease": "none"}, t0 + delay)
    k.anim(f)


def bouncing_ball(k, x, base, col="#ff5a5f", r=30, h=120, d=0.6):
    bid, sid = k.id("bb"), k.id("bb")
    k.add("props", f'<ellipse id="{sid}" cx="{x:.0f}" cy="{base:.0f}" rx="{r}" ry="7" fill="#000" opacity="0.14"/>'
                   f'<g transform="translate({x:.0f} {base - r:.0f})"><g id="{bid}"><circle r="{r}" fill="{col}"/>'
                   f'<path d="M{-r} 0 Q0 {-r * 0.7:.0f} {r} 0 M{-r} 0 Q0 {r * 0.7:.0f} {r} 0" stroke="#fff" stroke-width="5" fill="none"/></g></g>')
    k.anim(lambda st, t0, t1: (st.tw(f"#{bid}", {"y": -h, "rotation": 90, "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "power2.out"}, t0),
                               st.tw(f"#{sid}", {"attr": {"rx": r * 0.5}, "opacity": 0.06, "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "power2.out"}, t0)))


@theme("school", weathers=("clear", "cloudy", "windy", "rain", "snow"), arrangements=2)
def school(k):
    X = k.X
    snow = k.weather == "snow"
    if k.arr == 0:
        sky(k, 740, 900, 160)
        k.far_hills(680, ["#c0e49a", "#a8d888"] if not snow else ["#eef4fa", "#e0e8f2"])
        far_town(k, 790)
        k.add("mid", school_building(k, 1360, 790, 600, 300))
        k.add("mid", tree(k, X(1270), 800, 0.6, "round"))
        k.add("ground", f'<rect x="0" y="786" width="1920" height="12" fill="#e8e0d4"/>' + road(k, 798, 866) + kerb(866, 12) + pavement(k, 878, ("#f4ece0", "#e8dccb")))
        if k.weather == "rain":
            k.puddles(880)
        w1 = k.id("wh")
        mover(k, bus_svg("#ffc21e", w1, "#1f1f2f", school=True), 860, -1, 7.0, 7.0, glow=bus_glow(), wheels=w1, s=0.85)
        w2 = k.id("wh")
        mover(k, car_svg("#ff7ac6", w2), 860, 1, 4.5, 6.5, glow=car_glow(), wheels=w2, s=0.85)
        k.add("ground", hopscotch(X(250), 1040, 1.0, "#ffffff" if not snow else "#c8d4e4"))
        flag_on_pole(k, X(430), 930, 420, "#1f8fff", "#ffd23a", layer="over")
        put(k, "over", k.tree(X(110), 940, 0.95, "round"))
        put(k, "over", G(X(1500), 960, '<path d="M-90 0 V-60 Q-90 -90 -60 -90 H60 Q90 -90 90 -60 V0" stroke="#9aa0b0" stroke-width="8" fill="none"/>'
                                         + "".join(f'<g transform="translate({dx} 0)"><circle cx="-26" cy="-26" r="24" fill="none" stroke="#2a2a3a" stroke-width="6"/>'
                                                   f'<circle cx="26" cy="-26" r="24" fill="none" stroke="#2a2a3a" stroke-width="6"/>'
                                                   f'<path d="M-26 -26 L0 -60 L26 -26 M-6 -60 h20" stroke="{c}" stroke-width="7" fill="none" stroke-linejoin="round"/></g>'
                                                   for dx, c in ((-40, "#ff5a5f"), (50, "#2fb84a"))), 1.0, k.mirror))
        put(k, "over", lamp(k, X(1860), 940, 1.0, "over"))
        paper_plane(k, 330, 1, 8.0, 5.0)
    else:
        sky(k, 740, 1250, 160)
        k.far_hills(680, ["#c0e49a", "#a8d888"] if not snow else ["#eef4fa", "#e0e8f2"])
        k.far_trees(790, ("#6abb52", "#58a846") if not snow else ("#e2eaf4", "#d4dfec"))
        k.ground(830, ("#a6e070", "#6cbe44"), flowers=False)
        k.add("ground", pavement(k, 880, ("#f4ece0", "#e8dccb")))
        k.add("mid", school_building(k, -60, 880, 600, 330, "#c8e6ff", "#ff7a5a"))
        k.add("mid", k.fence(800, 540, 1920) if not k.mirror else k.fence(800, 0, 1380))
        k.add("props", school_bus_parked(k, X(1670), 960, 0.92, k.mirror))
        k.add("ground", hopscotch(X(760), 1050, 0.9, "#ffffff" if not snow else "#c8d4e4") + hopscotch(X(1180), 1060, 0.8, "#ffd23a" if not snow else "#c8d4e4"))
        if not snow:
            bouncing_ball(k, X(1380), 1040, "#ff5a5f", 28, 130, 0.55)
        k.add("mid", k.tree(X(1880), 830, 0.8, "autumn" if not snow else "round"))
        paper_plane(k, 300, -1, 8.0, 5.0)
        if k.weather == "rain":
            k.puddles(880)
    k.butterflies(1)


# ============================================================================================ market
def fruit_pile(kind, x, y, n=5):
    cols = {"apple": ("#ff4a4a", "#e83a3a"), "orange": ("#ffa02a", "#f08a1a"), "lemon": ("#ffe04a", "#f0c82a"), "grape": ("#a259ff", "#8a40e8"),
            "lime": ("#7ad048", "#5ab838"), "tomato": ("#ff5a3a", "#e8422a"), "plum": ("#c84a8a", "#a83a7a")}
    c = cols[kind]
    out = ""
    for row in range(2):
        for i in range(n - row):
            cx = x + (i - (n - row - 1) / 2) * 26
            cy = y - row * 20
            out += f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="14" fill="{c[(i + row) % 2]}"/><circle cx="{cx - 4:.0f}" cy="{cy - 5:.0f}" r="4" fill="#fff" opacity="0.5"/>'
    return out


def crate(x, y, w=150, h=50, col="#d89a5a"):
    return (f'<rect x="{x - w / 2:.0f}" y="{y:.0f}" width="{w}" height="{h}" rx="6" fill="{col}"/>'
            f'<path d="M{x - w / 2 + 8:.0f} {y + h / 2:.0f} h{w - 16}" stroke="{mix(col, "#000000", 0.2)}" stroke-width="4"/>')


def flower_bucket(x, y, col):
    stems = "".join(f'<path d="M{x + dx:.0f} {y} Q{x + dx * 1.6:.0f} {y - 40:.0f} {x + dx * 2:.0f} {y - 70:.0f}" stroke="#3f9a32" stroke-width="4" fill="none"/>' for dx in (-10, 0, 10))
    heads = "".join(f'<circle cx="{x + dx * 2:.0f}" cy="{y - 74:.0f}" r="14" fill="{col}"/><circle cx="{x + dx * 2:.0f}" cy="{y - 74:.0f}" r="5" fill="#ffd23a"/>' for dx in (-10, 0, 10))
    return stems + heads + f'<path d="M{x - 26:.0f} {y - 6:.0f} L{x + 26:.0f} {y - 6:.0f} L{x + 20:.0f} {y + 40:.0f} L{x - 20:.0f} {y + 40:.0f}z" fill="#8ab0d0"/>'


def stall(k, cx, base, w, cols, goods, roof_h=330, sign_col="#fff8ec"):
    """market stall centred at cx (already mirrored): counter, goods, posts, striped awning with flapping scallops"""
    cls = k.id("aw")
    x0 = cx - w / 2
    top = base - roof_h
    occlude(k, x0, x0 + w, top - 40)
    out = (f'<rect x="{x0 + 10:.0f}" y="{top:.0f}" width="12" height="{roof_h}" fill="#a0703a"/><rect x="{x0 + w - 22:.0f}" y="{top:.0f}" width="12" height="{roof_h}" fill="#a0703a"/>'
           f'<rect x="{x0 + 22:.0f}" y="{top + 40:.0f}" width="{w - 44:.0f}" height="{roof_h - 160:.0f}" fill="#fff4e4" opacity="0.6"/>')
    # goods shelf behind + counter
    out += goods(cx, base)
    out += (f'<rect x="{x0:.0f}" y="{base - 120:.0f}" width="{w}" height="120" rx="10" fill="#c8844a"/>'
            + "".join(f'<rect x="{x0 + 8 + i * (w - 16) / 5:.0f}" y="{base - 112:.0f}" width="{(w - 16) / 5 - 8:.0f}" height="104" rx="6" fill="#d89a5a"/>' for i in range(5))
            + f'<rect x="{x0 - 8:.0f}" y="{base - 130:.0f}" width="{w + 16}" height="18" rx="8" fill="#a8683a"/>')
    # roof
    out += (f'<path d="M{x0 - 30:.0f} {top + 10:.0f} L{cx:.0f} {top - 70:.0f} L{x0 + w + 30:.0f} {top + 10:.0f}z" fill="{cols[0]}"/>')
    n = 6
    for i in range(n):
        if i % 2:
            a = x0 - 30 + i * (w + 60) / n
            out += f'<path d="M{cx:.0f} {top - 70:.0f} L{a:.0f} {top + 10:.0f} L{a + (w + 60) / n:.0f} {top + 10:.0f}z" fill="{cols[1]}"/>'
    for i in range(n):
        a = x0 - 30 + i * (w + 60) / n
        ww = (w + 60) / n
        out += f'<g class="{cls}"><path d="M{a:.0f} {top + 8:.0f} h{ww:.1f} q0 30 {-ww / 2:.1f} 30 q{-ww / 2:.1f} 0 {-ww / 2:.1f} -30z" fill="{cols[i % 2]}"/></g>'
    if k.weather == "snow":
        out += f'<path d="M{x0 - 24:.0f} {top + 4:.0f} L{cx:.0f} {top - 74:.0f} L{x0 + w + 24:.0f} {top + 4:.0f} L{x0 + w:.0f} {top - 4:.0f} L{cx:.0f} {top - 50:.0f} L{x0:.0f} {top - 4:.0f}z" fill="#fff"/>'
    flutter(k, cls, 6, 0.6)
    sid = k.id("ssg")   # little hanging sign that swings
    out += (f'<path d="M{cx - 30:.0f} {top + 36:.0f} v24 M{cx + 30:.0f} {top + 36:.0f} v24" stroke="#6a5a5a" stroke-width="3"/>'
            f'<g id="{sid}"><rect x="{cx - 50:.0f}" y="{top + 58:.0f}" width="100" height="44" rx="12" fill="{sign_col}" stroke="{cols[0]}" stroke-width="5"/>'
            f'<circle cx="{cx - 18:.0f}" cy="{top + 80:.0f}" r="11" fill="{cols[0]}"/><circle cx="{cx + 6:.0f}" cy="{top + 80:.0f}" r="11" fill="#ffd23a"/><circle cx="{cx + 28:.0f}" cy="{top + 80:.0f}" r="9" fill="#7ad048"/></g>')
    swing(k, f"#{sid}", 5 if k.weather != "windy" else 11, 1.2, f"{cx:.0f} {top + 50:.0f}")
    if k.night:   # a warm lamp under the awning (added after the stall itself, see over_lights)
        k._pending.append(f'<ellipse cx="{cx:.0f}" cy="{top + 120:.0f}" rx="{w * 0.7:.0f}" ry="190" fill="{glow(k, GLOW, 0.45)}"/>'
                        f'<circle cx="{cx:.0f}" cy="{top + 52:.0f}" r="12" fill="#fff6c0"/>')
    return out


def fruit_goods(cx, base):
    out = ""
    for j, kind in enumerate(("apple", "orange", "lemon", "grape")):
        x = cx - 150 + j * 100
        out += crate(x, base - 170, 90, 44) + fruit_pile(kind, x, base - 180, 3)
    for j, kind in enumerate(("lime", "plum", "apple")):
        x = cx - 120 + j * 120
        out += fruit_pile(kind, x, base - 136, 4)
    return out


def flower_goods(cx, base):
    out = ""
    for j, c in enumerate(("#ff7ac6", "#ffd23a", "#ff5a5f", "#a259ff", "#ffffff")):
        out += flower_bucket(cx - 160 + j * 80, base - 176, c)
    return out


def veg_goods(cx, base):
    return f'<g transform="translate({cx:.0f} {base - 120:.0f}) scale(1.3) translate({-cx:.0f} {-(base - 120):.0f})">' + _veg_goods(cx, base) + '</g>'


def _veg_goods(cx, base):
    out = ""
    for j in range(4):   # carrots, cabbages, tomatoes, corn
        x = cx - 170 + j * 112
        out += crate(x, base - 170, 100, 44, "#c8945a")
        if j == 0:
            out += "".join(f'<path d="M{x - 30 + i * 15} {base - 166} l8 -40 l8 40z" fill="#ff8a2a"/><path d="M{x - 22 + i * 15} {base - 206} l-6 -14 M{x - 22 + i * 15} {base - 206} l6 -14" stroke="#3f9a32" stroke-width="4"/>' for i in range(4))
        elif j == 1:
            out += "".join(f'<circle cx="{x - 24 + i * 24}" cy="{base - 186}" r="20" fill="#7ad048"/><path d="M{x - 34 + i * 24} {base - 190} q10 -10 20 0" stroke="#5ab838" stroke-width="3" fill="none"/>' for i in range(3))
        elif j == 2:
            out += fruit_pile("tomato", x, base - 180, 3)
        else:
            out += "".join(f'<ellipse cx="{x - 24 + i * 24}" cy="{base - 196}" rx="10" ry="28" fill="#ffd23a"/><path d="M{x - 24 + i * 24} {base - 170} q-14 -20 -6 -40 M{x - 24 + i * 24} {base - 170} q14 -20 6 -40" stroke="#5ab838" stroke-width="4" fill="none"/>' for i in range(3))
    return out


def hanging_scale(k, x, y):
    sid = k.id("hs")
    out = (f'<g id="{sid}"><path d="M{x:.0f} {y:.0f} v40" stroke="#6a6a7a" stroke-width="4"/><circle cx="{x:.0f}" cy="{y + 62:.0f}" r="24" fill="#e8ecf4" stroke="#9aa0b0" stroke-width="5"/>'
           f'<path d="M{x:.0f} {y + 62:.0f} l10 -14" stroke="#ff5a5f" stroke-width="4"/><path d="M{x:.0f} {y + 86:.0f} v20 M{x - 40:.0f} {y + 140:.0f} L{x:.0f} {y + 106:.0f} L{x + 40:.0f} {y + 140:.0f}" stroke="#9aa0b0" stroke-width="3" fill="none"/>'
           f'<path d="M{x - 46:.0f} {y + 140:.0f} Q{x:.0f} {y + 170:.0f} {x + 46:.0f} {y + 140:.0f}z" fill="#c8ccd8"/>{fruit_pile("orange", x, y + 136, 2)}</g>')
    swing(k, f"#{sid}", 6 if k.weather != "windy" else 12, 1.3, f"{x:.0f} {y:.0f}")
    return out


def balloon_cart(k, x, base, flip=False):
    wc = k.id("wh")
    out = G(x, base, f'<rect x="-120" y="-150" width="240" height="110" rx="16" fill="#ff7ac6"/><rect x="-120" y="-150" width="240" height="26" rx="12" fill="#fff" opacity="0.5"/>'
                     f'<rect x="-110" y="-40" width="10" height="40" fill="#8a8a9a"/><path d="M120 -110 h50 q16 0 16 -16" stroke="#8a8a9a" stroke-width="8" fill="none" stroke-linecap="round"/>'
                     + wheel(-60, -26, 28, wc) + wheel(70, -26, 28, wc) + shadow(140, 0, 0.12), 1.0, flip)
    occlude(k, x - 140, x + 140, base - 600)
    for i, (dx, dy, c) in enumerate(((-60, -520, "#ff5a5f"), (0, -580, "#ffbf00"), (60, -530, "#1f8fff"), (-30, -460, "#2fb84a"), (40, -470, "#a259ff"), (-90, -440, "#ff8a3a"))):
        balloon(k, x + dx * (-1 if flip else 1), base + dy, c, 0.75, 220 + (dy + 580) * 0.9, "props")
    return out


@theme("market", weathers=("clear", "cloudy", "windy", "rain"), arrangements=2)
def market(k):
    X = k.X
    if k.arr == 0:
        sky(k, 720)
        far_city(k, 640, ("#c4d0ec", "#d4def4"))
        for i, (x, w, h, roof) in enumerate(((-20, 300, 380, "gable"), (280, 260, 330, "flat"), (540, 280, 300, "gable"), (820, 280, 280, "flat"),
                                             (1100, 270, 310, "gable"), (1370, 260, 340, "flat"), (1630, 310, 390, "gable"))):
            k.add("mid", building(k, x, 790, w, h, WALLS[(i * 3 + 1) % len(WALLS)], roof, ROOFS[(i + 1) % len(ROOFS)], None, door=True))
        k.add("ground", cobbles(k, 790))
        if k.weather == "rain":
            k.puddles(820)
        over_lights(k, "props", stall(k, X(260), 960, 440, ("#ff5a5f", "#ffffff"), fruit_goods))
        over_lights(k, "props", stall(k, X(1660), 960, 440, ("#2fb84a", "#ffffff"), flower_goods))
        string_lights(k, X(470), 610, X(1450), 610, 50)
        bunting(k, X(40), 590, X(470), 610, 24, size=0.8) if False else None
        k.add("props", crate(X(560), 1000, 120, 60) + fruit_pile("apple", X(560), 990, 4) if False else "")
        k.add("props", pigeon(k, X(1420), 1040, 1.0) + pigeon(k, X(520), 1060, 1.1, "#b0a8c0", True))
        front(k, G(X(1880), 1080, crate(0, -70, 160, 70, "#c8844a") + fruit_pile("orange", 0, -80, 5), 1.0))
    else:
        sky(k, 720, 980, 170)
        k.far_hills(660, ["#c0e49a", "#a8d888"])
        far_town(k, 780)
        # little tents far behind
        for i, x in enumerate((560, 860, 1160)):
            c = ("#ff5a5f", "#1f8fff", "#a259ff")[i]
            k.add("mid", G(X(x), 815, f'<path d="M-100 0 L-100 -80 L0 -150 L100 -80 L100 0z" fill="#fff8ec"/><path d="M-112 -74 L0 -156 L112 -74z" fill="{c}"/>'
                                      + "".join(f'<path d="M0 -156 L{-112 + j * 56} -74 L{-84 + j * 56} -74z" fill="#fff" opacity="0.8"/>' for j in range(0, 4, 2))
                                      + f'<path d="M-36 0 L0 -70 L36 0z" fill="{mix(c, "#000000", 0.25)}"/>'
                                      + "".join(f'<circle cx="{-70 + j * 28}" cy="-30" r="10" fill="{BRIGHT[(i + j) % 7]}"/>' for j in range(2)), 1.0))
            occlude(k, X(x) - 100, X(x) + 100, 815 - 156)
        k.add("ground", cobbles(k, 800))
        if k.weather == "rain":
            k.puddles(830)
        sx = X(1640)
        over_lights(k, "props", stall(k, sx, 960, 480, ("#ffbf00", "#ffffff"), veg_goods, 350))
        over_lights(k, "props", hanging_scale(k, sx + (-170 if not k.mirror else 170), 640))
        k.add("props", balloon_cart(k, X(270), 1010, k.mirror))
        k.add("props", lamp(k, X(520), 960, 0.95))
        bunting(k, X(-10), 560, X(520), 640, 30)
        string_lights(k, X(530), 630, X(1405), 600, 30)
        k.add("props", pigeon(k, X(1380), 1050, 1.0, "#a8b0c0", True))
    k.butterflies(1)


# ============================================================================================ fairground
def ferris_wheel(k, cx, cy, R, base, n=8, dps=14):
    wid = k.id("fw")
    cab_ids = []
    spokes = "".join(f'<path d="M0 0 L{R * math.cos(i * math.pi / n):.0f} {R * math.sin(i * math.pi / n):.0f} M0 0 L{-R * math.cos(i * math.pi / n):.0f} {-R * math.sin(i * math.pi / n):.0f}" stroke="#ffffff" stroke-width="6"/>' for i in range(n))
    cabs = ""
    bulbs = ""
    for i in range(n):
        a = 2 * math.pi * i / n
        px, py = R * math.cos(a), R * math.sin(a)
        cid = k.id("cab")
        cab_ids.append((cid, px, py))
        c = BRIGHT[i % len(BRIGHT)]
        cabs += (f'<g id="{cid}"><path d="M{px:.0f} {py:.0f} v18" stroke="#6a6a7a" stroke-width="5"/>'
                 f'<path d="M{px - 38:.0f} {py + 18:.0f} Q{px:.0f} {py - 4:.0f} {px + 38:.0f} {py + 18:.0f}z" fill="{c}"/>'
                 f'<rect x="{px - 34:.0f}" y="{py + 18:.0f}" width="68" height="54" rx="14" fill="{mix(c, "#ffffff", 0.25)}"/>'
                 f'<rect x="{px - 34:.0f}" y="{py + 44:.0f}" width="68" height="10" fill="{c}"/></g>')
    for i in range(n * 3):
        a = 2 * math.pi * i / (n * 3)
        bulbs += f'<circle cx="{R * math.cos(a):.0f}" cy="{R * math.sin(a):.0f}" r="7" fill="{"#fff6a0" if k.night else "#fffdf0"}"/>'
    legs = (f'<path d="M{cx - R * 0.55:.0f} {base} L{cx:.0f} {cy:.0f} L{cx + R * 0.55:.0f} {base}" stroke="#8a9ac8" stroke-width="22" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<path d="M{cx - R * 0.42:.0f} {base - (base - cy) * 0.25:.0f} L{cx + R * 0.42:.0f} {base - (base - cy) * 0.25:.0f}" stroke="#8a9ac8" stroke-width="10"/>')
    wheel_svg = (f'<g transform="translate({cx:.0f} {cy:.0f})"><g id="{wid}"><circle r="{R}" fill="none" stroke="#ff5a8a" stroke-width="14"/>'
                 f'<circle r="{R * 0.82:.0f}" fill="none" stroke="#ffd23a" stroke-width="6"/>{spokes}{bulbs}{cabs}</g>'
                 f'<circle r="26" fill="#ffd23a"/><circle r="10" fill="#ff5a8a"/></g>')
    occlude(k, cx - R, cx + R, cy - R)
    if k.night:
        lid = k.id("fwl")
        lb = "".join(f'<circle cx="{R * math.cos(2 * math.pi * i / (n * 3)):.0f}" cy="{R * math.sin(2 * math.pi * i / (n * 3)):.0f}" r="{16 if i % 2 else 9}" fill="{glow(k, ("#fff6a0", "#ff9ad0", "#9ae8ff")[i % 3], 0.9) if i % 2 else "#fffbe0"}"/>' for i in range(n * 3))
        k.add("lights", f'<g transform="translate({cx:.0f} {cy:.0f})"><g id="{lid}">{lb}</g><circle r="90" fill="{glow(k, "#ff9ad0", 0.4)}"/></g>')
    d = 1.0

    def f(st, t0, t1):
        D = t1 - t0 + 1
        st.tw(f"#{wid}", {"rotation": dps * D, "svgOrigin": "0 0", "duration": D, "ease": "none"}, t0)
        if k.night:
            st.tw(f"#{lid}", {"rotation": dps * D, "svgOrigin": "0 0", "duration": D, "ease": "none"}, t0)
        for cid, px, py in cab_ids:
            st.tw(f"#{cid}", {"rotation": -dps * D, "svgOrigin": f"{px:.0f} {py:.0f}", "duration": D, "ease": "none"}, t0)
    k.anim(f)
    return legs + wheel_svg


def carousel(k, cx, base, w=460, s=1.0):
    """stripy canopy with scallops + bulbs, poles with horses bobbing up and down"""
    hw = w / 2
    top = -340
    cls = k.id("cs")
    roof = f'<path d="M{-hw - 20:.0f} {top + 40} L0 {top - 120} L{hw + 20:.0f} {top + 40}z" fill="#ff5a8a"/>'
    for i in range(1, 8, 2):
        a = -hw - 20 + i * (w + 40) / 8
        roof += f'<path d="M0 {top - 120} L{a:.0f} {top + 40} L{a + (w + 40) / 8:.0f} {top + 40}z" fill="#fff4f8"/>'
    sc = ""
    for i in range(10):
        a = -hw - 20 + i * (w + 40) / 10
        ww = (w + 40) / 10
        sc += f'<g class="{cls}"><path d="M{a:.0f} {top + 38} h{ww:.1f} q0 28 {-ww / 2:.1f} 28 q{-ww / 2:.1f} 0 {-ww / 2:.1f} -28z" fill="{("#ffd23a", "#1f8fff")[i % 2]}"/></g>'
    bulbs = "".join(f'<circle cx="{-hw - 10 + i * (w + 20) / 12:.0f}" cy="{top + 46}" r="6" fill="#fffbe0"/>' for i in range(13))
    horses = ""
    hids = []
    for i, dx in enumerate((-hw * 0.62, 0, hw * 0.62)):
        hid = k.id("hr")
        hids.append(hid)
        c = ("#ffffff", "#ffd8a8", "#d8c8ff")[i]
        horses += (f'<path d="M{dx:.0f} {top + 60} V-40" stroke="#ffd23a" stroke-width="8"/>'
                   f'<g id="{hid}"><g transform="translate({dx:.0f} -150)">'
                   f'<path d="M-40 10 L-52 60 M-20 14 L-26 66 M30 14 L40 62 M46 6 L66 50" stroke="{mix(c, "#8a6a5a", 0.3)}" stroke-width="10" stroke-linecap="round"/>'
                   f'<ellipse cx="0" cy="0" rx="62" ry="30" fill="{c}"/><path d="M40 -10 Q60 -70 86 -66 Q100 -50 84 -36 Q70 -30 62 0z" fill="{c}"/>'
                   f'<path d="M50 -48 Q40 -70 56 -76 Q50 -60 66 -52z" fill="{BRIGHT[i * 2]}"/><circle cx="80" cy="-56" r="4" fill="#222"/>'
                   f'<path d="M-58 -6 Q-90 0 -84 40" stroke="{BRIGHT[i * 2]}" stroke-width="12" fill="none" stroke-linecap="round"/>'
                   f'<rect x="-22" y="-34" width="40" height="20" rx="8" fill="{BRIGHT[i * 2 + 1]}"/></g></g>')
    body = (f'<ellipse cx="0" cy="-20" rx="{hw + 20:.0f}" ry="30" fill="#c8844a"/><rect x="{-hw - 20:.0f}" y="-50" width="{w + 40}" height="34" fill="#ffd23a"/>'
            f'<ellipse cx="0" cy="-50" rx="{hw + 20:.0f}" ry="24" fill="#ff9ad0"/>'
            f'<rect x="-30" y="{top + 40}" width="60" height="{-top - 90}" fill="#fff4e4"/>'
            + horses + roof + sc + bulbs)
    pennant(k, cx, base + (top - 120) * s, "#ffd23a", s, "props")
    occlude(k, cx - hw * s, cx + hw * s, base + (top - 120) * s)
    flutter(k, cls, 5, 0.5)
    for i, hid in enumerate(hids):
        yoyo(k, f"#{hid}", {"y": -36}, 0.9, i * 0.45)
    if k.night:
        bl = k.id("cb")
        k.add("lights", G(cx, base, f'<g id="{bl}">' + "".join(f'<circle cx="{-hw - 10 + i * (w + 20) / 12:.0f}" cy="{top + 46}" r="{14 if i % 2 else 8}" fill="{glow(k, "#fff6a0", 0.9) if i % 2 else "#fffbe0"}"/>' for i in range(13))
                              + f'</g><ellipse cx="0" cy="-160" rx="{hw:.0f}" ry="160" fill="{glow(k, "#ffd8a0", 0.35)}"/>', s))
        yoyo(k, f"#{bl}", {"opacity": 0.6}, 0.4)
    return G(cx, base, body, s)


def tent(k, x, base, s=1.0, col="#ff5a5f"):
    occlude(k, x - 170 * s, x + 170 * s, base - 200 * s)
    stripes = "".join(f'<path d="M0 -260 L{-150 + i * 60} -100 L{-120 + i * 60} -100z" fill="#ffffff"/>' for i in range(0, 5, 2))
    out = G(x, base, f'<rect x="-150" y="-110" width="300" height="110" fill="{col}"/>' + "".join(f'<rect x="{-150 + i * 60}" y="-110" width="30" height="110" fill="#fff"/>' for i in range(5))
                     + f'<path d="M-170 -100 L0 -260 L170 -100z" fill="{col}"/>{stripes}<path d="M-40 0 Q0 -90 40 0z" fill="#5a3a5a"/>'
                     + "".join(f'<path d="M{-170 + i * 34} -100 q17 24 34 0z" fill="{("#ffd23a", col)[i % 2]}"/>' for i in range(10)), s)
    pennant(k, x, base - 260 * s, "#ffd23a", s * 0.9, "mid")
    return out


def helter_skelter(k, x, base, s=1.0):
    hw = 80
    body = f'<rect x="{-hw}" y="-560" width="{hw * 2}" height="560" fill="#fff4e4"/>' + "".join(f'<rect x="{-hw}" y="{-560 + i * 70}" width="{hw * 2}" height="35" fill="#ff5a5f"/>' for i in range(8))
    for i in range(4):   # spiral slide bands wrapping the tower
        y = -500 + i * 130
        body += (f'<path d="M{-hw - 50} {y + 60} Q0 {y + 20} {hw + 50} {y} L{hw + 50} {y + 30} Q0 {y + 50} {-hw - 50} {y + 90}z" fill="#ffd23a"/>'
                 f'<path d="M{-hw - 50} {y + 60} Q0 {y + 20} {hw + 50} {y}" stroke="#ff8a2a" stroke-width="6" fill="none"/>')
    body += (f'<path d="M{-hw - 30} -560 L0 -700 L{hw + 30} -560z" fill="#1f8fff"/><path d="M-40 -560 L0 -700 L40 -560z" fill="#7ac0ff"/>'
             f'<rect x="-30" y="-120" width="60" height="120" rx="30" fill="#5a3a5a"/>'
             f'<path d="M{-hw - 50} 0 Q{-hw - 160} -10 {-hw - 200} 0 L{-hw - 200} 0" stroke="#ffd23a" stroke-width="40" stroke-linecap="round" fill="none" opacity="0"/>')
    pennant(k, x, base - 700 * s, "#ffd23a", s * 1.1, "props")
    occlude(k, x - (hw + 50) * s, x + (hw + 50) * s, base - 700 * s)
    if k.night:
        k.add("lights", "".join(f'<circle cx="{x + (-hw - 40 + j * 46) * s:.0f}" cy="{base + (-470 + i * 130 + 50 - j * 9) * s:.0f}" r="7" fill="#fffbe0"/>' for i in range(4) for j in range(6)))
    return G(x, base, body, s)


@theme("fairground", weathers=("clear", "cloudy", "windy"), arrangements=2)
def fairground(k):
    X = k.X
    if k.arr == 0:
        sky(k, 740, 1250, 160)
        k.far_hills(690, ["#c8e8a0", "#b0dc88"])
        k.far_trees(790)
        k.ground(840, ("#a6e070", "#6cbe44"), flowers=False)
        k.add("ground", '<path d="M0 1080 L0 930 Q960 880 1920 930 L1920 1080z" fill="#f2dcb0"/>')
        for i, (x, c) in enumerate(((640, "#1f8fff"), (900, "#ff5a5f"), (1170, "#2fb84a"))):
            k.add("mid", tent(k, X(x), 830, 0.62, c))
        k.add("props", ferris_wheel(k, X(300), 420, 250, 900, 8, 16))
        k.add("props", carousel(k, X(1650), 950, 440, 1.0))
        string_lights(k, X(540), 470, X(1420), 470, 30)
        for i, (dx, c) in enumerate(((0, "#ff5a5f"), (50, "#ffbf00"), (-40, "#2fb84a"))):
            balloon(k, X(1880) + dx, 600 - i * 50, c, 0.8, 300 + i * 50)
    else:
        sky(k, 740, 1100, 170)
        k.far_hills(680, ["#c8e8a0", "#b0dc88"])
        k.add("far", ferris_wheel(k, X(1350), 480, 170, 790, 8, 12).replace("stroke-width=\"22\"", "stroke-width=\"14\""))
        far_town(k, 800, ("#c4d4ee", "#d4e0f4"))
        k.ground(840, ("#a6e070", "#6cbe44"), flowers=False)
        k.add("ground", '<path d="M0 1080 L0 920 Q960 900 1920 920 L1920 1080z" fill="#f2dcb0"/>')
        k.add("mid", tent(k, X(1000), 840, 0.7, "#a259ff"))
        k.add("props", carousel(k, X(290), 960, 500, 1.0))
        k.add("props", helter_skelter(k, X(1720), 950, 0.95))
        bunting(k, X(560), 520, X(1600), 450, 30)
        balloon(k, X(560), 640, "#ff5a5f", 0.8, 240)
        balloon(k, X(1500), 620, "#1f8fff", 0.8, 260)
    if k.night:
        k.fireflies(6)
    k.butterflies(1)


# ============================================================================================ train station
def train_svg(k, kind, wc, cars=3):
    """engine at the right (facing right), carriages trailing to the left. Returns (body, glow, smoke_ids)"""
    out, gl = "", ""
    smoke = []
    cols = ["#ff5a5f", "#1f8fff", "#2fb84a", "#ffbf00", "#a259ff"]
    if kind == "steam":
        out += (f'<rect x="-20" y="-200" width="110" height="170" rx="12" fill="#2fb84a"/><rect x="-30" y="-214" width="130" height="22" rx="8" fill="#1f8a3a"/>'
                f'<rect x="0" y="-180" width="70" height="60" rx="10" fill="#cfeeff"/>'
                f'<rect x="90" y="-150" width="220" height="110" rx="50" fill="#ff5a5f"/><rect x="290" y="-140" width="30" height="90" rx="12" fill="#e8423a"/>'
                f'<rect x="230" y="-230" width="40" height="84" fill="#3a3a4a"/><rect x="220" y="-244" width="60" height="22" rx="8" fill="#3a3a4a"/>'
                f'<circle cx="160" cy="-160" r="20" fill="#ffd23a"/><path d="M320 -40 L360 -20 L320 -20z" fill="#3a3a4a"/>'
                f'<circle cx="318" cy="-110" r="12" fill="#fff6a0"/>'
                + wheel(30, -30, 30, wc, "#ff5a5f") + wheel(150, -30, 30, wc, "#ff5a5f") + wheel(250, -30, 30, wc, "#ff5a5f")
                + '<path d="M30 -30 L250 -30" stroke="#c8ccd8" stroke-width="8"/>')
        for i in range(3):
            sid = k.id("smk")
            smoke.append(sid)
            out += f'<circle id="{sid}" cx="250" cy="-260" r="{20 + i * 6}" fill="#ffffff" opacity="0.85"/>'
        gl += f'<circle cx="318" cy="-110" r="40" fill="{glow(k, "#fff6a0", 0.8)}"/><path d="M330 -116 L700 -170 L700 -40 L330 -104z" fill="#fff3a0" opacity="0.18"/>'
        x = -40
        for c in range(cars):
            col = cols[c % len(cols)]
            out += (f'<rect x="{x - 250}" y="-190" width="240" height="150" rx="20" fill="{col}"/><rect x="{x - 260}" y="-202" width="260" height="20" rx="8" fill="{mix(col, "#000000", 0.2)}"/>'
                    + "".join(f'<rect x="{x - 230 + j * 74}" y="-170" width="56" height="54" rx="10" fill="#cfeeff"/>' for j in range(3))
                    + wheel(x - 200, -30, 26, wc) + wheel(x - 60, -30, 26, wc) + f'<rect x="{x - 10}" y="-80" width="30" height="10" fill="#5a5a6a"/>')
            gl += "".join(f'<rect x="{x - 230 + j * 74}" y="-170" width="56" height="54" rx="10" fill="{GLOW}" opacity="0.8"/>' for j in range(3))
            x -= 270
    else:   # modern rounded train
        body_col, stripe = "#ffffff", "#1f8fff"
        out += (f'<path d="M-20 -40 L-20 -200 Q-20 -214 -6 -214 L250 -214 Q330 -210 380 -120 Q396 -80 380 -40z" fill="{body_col}"/>'
                f'<path d="M260 -200 Q320 -196 358 -130 L270 -130z" fill="#3a4a7a"/><rect x="-20" y="-90" width="400" height="20" fill="{stripe}"/>'
                f'<rect x="-20" y="-64" width="400" height="10" fill="#ff5a5f"/>'
                + "".join(f'<rect x="{10 + j * 76}" y="-180" width="56" height="50" rx="10" fill="#3a4a7a"/>' for j in range(3))
                + f'<ellipse cx="372" cy="-60" rx="8" ry="10" fill="#fff6a0"/>' + wheel(60, -30, 24, wc) + wheel(300, -30, 24, wc))
        gl += ("".join(f'<rect x="{10 + j * 76}" y="-180" width="56" height="50" rx="10" fill="{GLOW}" opacity="0.8"/>' for j in range(3))
               + f'<circle cx="372" cy="-60" r="34" fill="{glow(k, "#fff6a0", 0.8)}"/><path d="M380 -66 L760 -110 L760 -10 L380 -54z" fill="#fff3a0" opacity="0.18"/>')
        x = -40
        for c in range(cars):
            out += (f'<rect x="{x - 300}" y="-214" width="300" height="174" rx="18" fill="{body_col}"/><rect x="{x - 300}" y="-90" width="300" height="20" fill="{stripe}"/>'
                    f'<rect x="{x - 300}" y="-64" width="300" height="10" fill="#ff5a5f"/>'
                    + "".join(f'<rect x="{x - 280 + j * 70}" y="-180" width="54" height="50" rx="10" fill="#3a4a7a"/>' for j in range(4))
                    + f'<rect x="{x - 10}" y="-190" width="20" height="140" fill="#c8ccd8"/>' + wheel(x - 240, -30, 24, wc) + wheel(x - 60, -30, 24, wc))
            gl += "".join(f'<rect x="{x - 280 + j * 70}" y="-180" width="54" height="50" rx="10" fill="{GLOW}" opacity="0.8"/>' for j in range(4))
            x -= 310
    return out, gl, smoke


def run_train(k, y, kind="modern", dir=1, dur=6.0, gap=6.0, cars=3, s=1.0, layer="props", hide=()):
    wc = k.id("wh")
    body, gl, smoke = train_svg(k, kind, wc, cars)
    length = (cars * (270 if kind == "steam" else 310) + 400) * s
    mover(k, body, y, dir, dur, gap, layer=layer, glow=gl, wheels=wc, s=s, span=(-400 * s, 1920 + length), hide=hide)
    if smoke:
        def puff(st, t0, t1):
            for i, sid in enumerate(smoke):
                st.tw(f"#{sid}", {"y": -120, "x": -80, "scale": 2.2, "opacity": 0, "transformOrigin": "50% 50%", "duration": 1.2, "repeat": rep(t0, t1, 1.2), "ease": "none"}, t0 - i * 0.4)
        k.anim(puff)


def track(k, y, sleepers=True):
    out = f'<rect x="0" y="{y - 26}" width="1920" height="40" fill="#b8aa98"/>'
    if sleepers:
        out += "".join(f'<rect x="{x}" y="{y - 20}" width="26" height="30" rx="4" fill="#8a6a4a"/>' for x in range(6, 1920, 54))
    out += f'<rect x="0" y="{y - 14}" width="1920" height="7" fill="#7a8090"/><rect x="0" y="{y + 2}" width="1920" height="7" fill="#7a8090"/>'
    return out


def rail_signal(k, x, base, s=1.0, period=12.0, layer="props"):
    rid, gid = k.id("sg"), k.id("sg")
    put(k, layer, G(x, base, '<rect x="-8" y="-420" width="16" height="420" fill="#4a5068"/><rect x="-34" y="-470" width="68" height="120" rx="16" fill="#2a2f42"/>'
                              '<ellipse cx="0" cy="0" rx="34" ry="8" fill="#4a5068"/>', s))
    k.add("lights", G(x, base, f'<circle id="{rid}" cy="-440" r="17" fill="#ff4a4a"/><circle id="{gid}" cy="-384" r="17" fill="#2a5a3a"/>', s))

    def f(st, t0, t1):
        t = t0
        while t < t1:
            st.tw(f"#{rid}", {"attr": {"fill": "#ff4a4a"}}, t, "set")
            st.tw(f"#{gid}", {"attr": {"fill": "#2a5a3a"}}, t, "set")
            st.tw(f"#{rid}", {"attr": {"fill": "#5a2a2a"}}, t + period / 2, "set")
            st.tw(f"#{gid}", {"attr": {"fill": "#3ae86a"}}, t + period / 2, "set")
            t += period
    k.anim(f)


def semaphore(k, x, base, s=1.0, flip=False):
    aid = k.id("sm")
    body = (f'<rect x="-8" y="-380" width="16" height="380" fill="#f4f4f4"/><rect x="-8" y="-380" width="16" height="380" fill="#000" opacity="0.06"/>'
            f'<path d="M-24 -390 L0 -420 L24 -390z" fill="#3a3a4a"/>'
            f'<g id="{aid}"><rect x="0" y="-360" width="130" height="28" rx="4" fill="#ff4a4a"/><rect x="96" y="-360" width="12" height="28" fill="#fff"/></g>'
            f'<circle cx="0" cy="-346" r="10" fill="#3a3a4a"/><ellipse cx="0" cy="0" rx="34" ry="8" fill="#6a6a7a"/>')
    swing(k, f"#{aid}", 0, 2.5, "0 -346", 0, a0=-35)
    return G(x, base, body, s, flip)


def water_tower(k, x, base, s=1.0):
    snow = k.weather == "snow"
    return G(x, base, '<path d="M-90 0 L-70 -260 M90 0 L70 -260 M-80 -130 L80 -130 M-84 -60 L84 -60" stroke="#8a6a4a" stroke-width="14" stroke-linecap="round"/>'
                      '<rect x="-110" y="-420" width="220" height="170" rx="20" fill="#c8794a"/>' + "".join(f'<rect x="-110" y="{-400 + i * 40}" width="220" height="6" fill="#a8603a"/>' for i in range(4))
                      + '<path d="M-124 -414 L0 -490 L124 -414z" fill="#5a6a9a"/>' + ('<path d="M-126 -414 L0 -494 L126 -414 L100 -420 L0 -470 L-100 -420z" fill="#fff"/>' if snow else "")
                      + '<path d="M110 -300 h40 v100" stroke="#4a5068" stroke-width="10" fill="none" stroke-linecap="round"/>', s)


@theme("train_station", weathers=("clear", "cloudy", "windy", "rain", "snow"), arrangements=2)
def train_station(k):
    X = k.X
    snow = k.weather == "snow"
    if k.arr == 0:
        sky(k, 720, 1100, 160)
        far_city(k, 680, ("#bccbea", "#ccd8f0"))
        hedge = "#7cc456" if not snow else "#eef4fa"
        k.add("mid", f'<rect x="0" y="690" width="1920" height="130" fill="{"#e8f0f8" if snow else "#9ad070"}"/>'
                     + "".join(f'<circle cx="{x}" cy="{712 + (x // 70 % 2) * 8}" r="{44 + (x // 70 % 3) * 6}" fill="{hedge}"/>' for x in range(0, 1960, 70))
                     + '<rect x="0" y="726" width="1920" height="80" fill="#e8b89a"/>'
                     + "".join(f'<rect x="{x + (r % 2) * 40}" y="{730 + r * 19}" width="74" height="15" rx="4" fill="#f2c8ac"/>' for r in range(4) for x in range(-40, 1920, 80))
                     + '<rect x="0" y="720" width="1920" height="12" rx="4" fill="#d8a88a"/>')
        k.add("ground", track(k, 820) + f'<rect x="0" y="846" width="1920" height="30" fill="#d8d0c4"/>' + pavement(k, 870, ("#ece4d8", "#ddd0bc"))
              + '<rect x="0" y="878" width="1920" height="12" fill="#ffd23a"/>')
        if k.weather == "rain":
            k.puddles(890)
        bxl = left(k, -40, 470)
        run_train(k, 836, "modern", 1, 5.5, 7.0, 3, 0.9, layer="ground", hide=[(bxl, bxl + 470, 600)])
        # station building on the platform
        k.add("props", building(k, -40, 960, 470, 330, "#ffe6b8", "flat", "#5a6a9a", None, door=False))
        bx = left(k, -40, 470)
        k.add("props", f'<rect x="{bx + 160:.0f}" y="{960 - 150}" width="150" height="150" rx="20" fill="#a0603a"/>'
                       f'<rect x="{bx + 176:.0f}" y="{960 - 136}" width="54" height="80" rx="10" fill="{GLOW if k.night else "#cfeeff"}"/><rect x="{bx + 240:.0f}" y="{960 - 136}" width="54" height="80" rx="10" fill="{GLOW if k.night else "#cfeeff"}"/>'
                       + clock(k, bx + 235, 960 - 380, 50, "#ffd23a"))
        # canopy over the left part of the platform
        cx0 = left(k, 400, 140)
        k.add("props", f'<rect x="{cx0 + 60:.0f}" y="600" width="16" height="360" fill="#5a6a9a"/>'
                       f'<path d="M{left(k, -40, 600) - 0:.0f} 590 h600 l-30 40 h-540z" fill="#ff5a5f" transform="translate(0 0)"/>' if False else "")
        rail_signal(k, X(1450), 960, 0.9, 11.5, "over")
        put(k, "over", bench(X(1650), 960, 0.9, "#2fb84a"))
        put(k, "over", lamp(k, X(1860), 960, 1.0, "over"))
        # hanging departure board
        put(k, "over", G(X(1650), 470, '<path d="M-60 -80 V0 M60 -80 V0" stroke="#5a6a7a" stroke-width="6"/><rect x="-120" y="0" width="240" height="90" rx="14" fill="#2a2f4a"/>'
                                        '<rect x="-104" y="16" width="208" height="16" rx="6" fill="#ffd23a" opacity="0.8"/><rect x="-104" y="42" width="150" height="12" rx="6" fill="#7ae0ff" opacity="0.8"/>'
                                        '<rect x="-104" y="62" width="180" height="12" rx="6" fill="#7ae0ff" opacity="0.6"/>', 1.0))
        put(k, "over", G(X(1650), 390, '<rect x="-140" y="-14" width="280" height="14" rx="6" fill="#5a6a7a"/>', 1.0) + G(X(1530), 390, '<rect x="-7" y="0" width="14" height="570" fill="#5a6a7a"/>', 1.0))
        k.add("props", pigeon(k, X(600), 1040, 1.0))
    else:
        sky(k, 740, 900, 170)
        k.far_hills(660, ["#c0e49a", "#a8d888"] if not snow else ["#eef4fa", "#e0e8f2"])
        k.far_trees(760, ("#6abb52", "#58a846") if not snow else ("#e2eaf4", "#d4dfec"))
        k.ground(800, ("#a6e070", "#6cbe44"))
        k.add("ground", f'<path d="M0 800 Q960 780 1920 800 L1920 880 L0 880z" fill="{"#f0f4fa" if snow else "#c8b49a"}"/>' + track(k, 850)
              + f'<rect x="0" y="876" width="1920" height="34" rx="6" fill="{"#f4f6fa" if snow else "#e8dcc8"}"/><rect x="0" y="880" width="1920" height="8" fill="#fff" opacity="0.6"/>')
        sl = left(k, 1440, 420)
        run_train(k, 866, "steam", -1, 7.5, 6.0, 3, 0.85, layer="ground", hide=[(sl - 20, sl + 440, 540)])
        put(k, "over", water_tower(k, X(210), 900, 1.0))
        put(k, "over", semaphore(k, X(470), 920, 0.9, k.mirror))
        # little country station
        k.add("props", building(k, 1440, 920, 420, 250, "#fff0d0", "gable", "#e8574f", None, door=True))
        k.add("props", clock(k, X(1650), 600, 34, "#ffd23a"))
        k.add("props", "".join(G(X(x), 920, '<rect x="-60" y="-34" width="120" height="34" rx="6" fill="#c8794a"/>' + ("".join(f'<circle cx="{dx}" cy="-40" r="14" fill="{c}"/>' for dx, c in ((-36, "#ff7ac6"), (0, "#ffd23a"), (36, "#ff5a5f"))) if not snow else '<ellipse cy="-36" rx="60" ry="12" fill="#fff"/>'), 1.0) for x in (1480, 1820)))
        put(k, "over", lamp(k, X(1400), 935, 0.9, "over"))
        front(k, k.bush(X(80), 1100, 1.0))
    k.butterflies(1)


# ============================================================================================ fairytale castle
def castle(k, cx, base, s=1.0, wall="#f6e8ff", shade="#e2cff4"):
    """storybook castle centred at cx: keep, four towers with cone roofs and waving pennants, gate"""
    snow = k.weather == "snow"
    roofs = ["#ff7ac6", "#a259ff", "#5ab0ff", "#ff7ac6", "#a259ff"]
    out = ""
    towers = [(-300, 330, 70), (300, 330, 70), (-150, 470, 80), (150, 470, 80), (0, 580, 95)]

    def crenel(x0, x1, y):
        return "".join(f'<rect x="{x:.0f}" y="{y - 24}" width="26" height="28" rx="4" fill="{wall}"/>' for x in range(int(x0), int(x1) - 20, 44))
    # back wall
    out += f'<rect x="-330" y="-260" width="660" height="260" fill="{wall}"/>' + crenel(-330, 330, -260) + f'<rect x="200" y="-260" width="130" height="260" fill="{shade}" opacity="0.6"/>'
    order = [4, 2, 3, 0, 1]
    for i in order:
        tx, th, tw = towers[i]
        out += (f'<rect x="{tx - tw / 2}" y="{-th}" width="{tw}" height="{th}" fill="{wall}"/><rect x="{tx + tw / 2 - 18}" y="{-th}" width="18" height="{th}" fill="{shade}"/>'
                f'<path d="M{tx - tw / 2 - 18} {-th + 4} L{tx} {-th - tw * 1.5:.0f} L{tx + tw / 2 + 18} {-th + 4}z" fill="{roofs[i]}"/>'
                f'<path d="M{tx} {-th - tw * 1.5:.0f} L{tx + tw / 2 + 18} {-th + 4} L{tx + 6} {-th + 4}z" fill="#000" opacity="0.1"/>'
                + (f'<path d="M{tx - tw / 2 - 20} {-th + 4} L{tx} {-th - tw * 1.5 - 4:.0f} L{tx + tw / 2 + 20} {-th + 4} L{tx + tw / 2} {-th - 6} L{tx} {-th - tw * 1.1:.0f} L{tx - tw / 2} {-th - 6}z" fill="#fff"/>' if snow else ""))
        pennant(k, cx + tx * s, base + (-th - tw * 1.5) * s, BRIGHT[i], s, "mid")
    out += crenel(-120, 120, -310) + f'<rect x="-120" y="-310" width="240" height="60" fill="{wall}"/>'
    # gate
    out += (f'<path d="M-70 0 V-130 Q0 -200 70 -130 V0z" fill="#8a5a8a"/><path d="M-56 0 V-126 Q0 -184 56 -126 V0z" fill="#a0703a"/>'
            + "".join(f'<path d="M{x} -170 V0" stroke="#8a5a3a" stroke-width="5"/>' for x in range(-40, 50, 20)) +
            f'<circle cx="0" cy="-232" r="34" fill="#ffd23a"/><path d="M0 -252 l6 13 14 2 -10 10 2 14 -12 -7 -12 7 2 -14 -10 -10 14 -2z" fill="#fff"/>')
    out = G(cx, base, out, s)
    # windows: absolute positions so their night glow lines up
    for i in order:
        tx, th, tw = towers[i]
        for wy in range(-th + 50, -170, 120):
            out += window(k, cx + (tx - 14) * s, base + wy * s, 28 * s, 46 * s, lit=True, col="#bfe6ff", frame="#c8a8e8", sill=False, arch=True)
    for wx in (-240, 220):
        out += window(k, cx + wx * s, base - 200 * s, 30 * s, 48 * s, lit=True, col="#bfe6ff", frame="#c8a8e8", sill=False, arch=True)
    occlude(k, cx - 340 * s, cx + 340 * s, base - 700 * s)
    return out


def rainbow(k, cx, base, r, op=0.55):
    if k.night or k.weather not in ("clear", "windy") or k.time == "sunset":
        return
    cols = ["#ff5a5f", "#ff9a3a", "#ffd23a", "#5ad06a", "#4aa8ff", "#a87aff"]
    rid = k.id("rb")
    k.add("far", f'<g id="{rid}" opacity="{op}">' + "".join(f'<path d="M{cx - r + i * 26:.0f} {base} A{r - i * 26:.0f} {r - i * 26:.0f} 0 0 1 {cx + r - i * 26:.0f} {base}" fill="none" stroke="{c}" stroke-width="27"/>' for i, c in enumerate(cols)) + '</g>')
    yoyo(k, f"#{rid}", {"opacity": op * 0.6}, 2.5)


def sparkles(k, n, x0, x1, y0, y1, col="#ffffff", layer="props"):
    for i in range(n):
        sid = k.id("spk")
        x, y, r = k.rnd.uniform(x0, x1), k.rnd.uniform(y0, y1), k.rnd.uniform(8, 16)
        k.add("lights" if k.night else layer, f'<g transform="translate({x:.0f} {y:.0f})"><path id="{sid}" d="M0 {-r} Q2 -2 {r} 0 Q2 2 0 {r} Q-2 2 {-r} 0 Q-2 -2 0 {-r}z" fill="{col}"/></g>')
        d = 0.6 + (i % 4) * 0.2
        k.anim(lambda st, t0, t1, sid=sid, d=d, i=i: st.tw(f"#{sid}", {"scale": 0.1, "rotation": 90, "opacity": 0.2, "transformOrigin": "50% 50%", "duration": d, "yoyo": True,
                                                                     "repeat": rep(t0, t1, d), "ease": "sine.inOut"}, t0 + i * 0.13))


def fireworks(k, spots):
    """night only: bursts of coloured dots that grow and fade, again and again"""
    if not k.night:
        return
    for i, (x, y, c) in enumerate(spots):
        fid = k.id("fwk")
        dots = "".join(f'<circle cx="{70 * math.cos(a):.0f}" cy="{70 * math.sin(a):.0f}" r="7" fill="{c}"/><circle cx="{40 * math.cos(a + 0.2):.0f}" cy="{40 * math.sin(a + 0.2):.0f}" r="5" fill="#fff8d0"/>'
                       for a in [j * math.pi / 7 for j in range(14)])
        k.add("lights", f'<g transform="translate({k.X(x):.0f} {y})"><g id="{fid}" opacity="0"><circle r="90" fill="{glow(k, c, 0.5)}"/>{dots}</g></g>')
        per = 2.6 + i * 0.4

        def f(st, t0, t1, fid=fid, per=per, i=i):
            t = t0 + i * 0.9
            while t < t1:
                st.tw(f"#{fid}", {"scale": 0.2, "opacity": 1, "transformOrigin": "50% 50%"}, t, "set")
                st.tw(f"#{fid}", {"scale": 1.3, "duration": 1.0, "ease": "power2.out"}, t)
                st.tw(f"#{fid}", {"opacity": 0, "duration": 0.6, "ease": "power1.in"}, t + 0.6)
                t += per
        k.anim(f)


def toadstool(x, base, s=1.0, cap="#ff4a5a"):
    return G(x, base, f'<path d="M-18 0 Q-22 -50 -14 -70 L14 -70 Q22 -50 18 0z" fill="#fff4e4"/><path d="M-60 -64 Q-56 -130 0 -132 Q56 -130 60 -64z" fill="{cap}"/>'
                      '<circle cx="-28" cy="-96" r="9" fill="#fff"/><circle cx="10" cy="-112" r="8" fill="#fff"/><circle cx="34" cy="-84" r="7" fill="#fff"/>', s)


def mushroom_house(k, x, base, s=1.0):
    snow = k.weather == "snow"
    chim = k.id("mh")
    out = G(x, base, f'<path d="M-110 0 Q-120 -150 -90 -200 L90 -200 Q120 -150 110 0z" fill="#fff4e4"/><path d="M60 -200 Q100 -120 110 0 L80 0 Q76 -120 40 -200z" fill="#000" opacity="0.06"/>'
                     f'<path d="M-40 0 V-80 Q0 -126 40 -80 V0z" fill="#c8844a"/><circle cx="26" cy="-46" r="5" fill="#ffd23a"/>'
                     f'<path d="M-190 -180 Q-180 -380 0 -386 Q180 -380 190 -180 Q0 -150 -190 -180z" fill="#ff4a5a"/>'
                     + ("".join(f'<circle cx="{dx}" cy="{dy}" r="{r}" fill="#fff"/>' for dx, dy, r in ((-110, -250, 24), (-20, -330, 20), (80, -280, 28), (140, -210, 14), (-150, -200, 12))) if not snow else
                        '<path d="M-180 -230 Q-170 -390 0 -396 Q170 -390 180 -230 Q0 -300 -180 -230z" fill="#fff"/>')
                     + f'<rect x="90" y="-420" width="34" height="80" rx="6" fill="#a8603a"/>', s)
    out += window(k, x - 82 * s, base - 160 * s, 46 * s, 46 * s, lit=True, arch=True, frame="#c8844a", sill=False)
    smoke = "".join(f'<circle id="{chim}{i}" cx="{x + 107 * s:.0f}" cy="{base - 430 * s:.0f}" r="{14 + i * 5}" fill="#ffffff" opacity="0.8"/>' for i in range(3))
    k.anim(lambda st, t0, t1: [st.tw(f"#{chim}{i}", {"y": -120, "x": 30, "scale": 1.8, "opacity": 0, "transformOrigin": "50% 50%", "duration": 2.4, "repeat": rep(t0, t1, 2.4), "ease": "none"}, t0 - i * 0.8) for i in range(3)])
    return out + smoke


@theme("fairytale_castle", weathers=("clear", "cloudy", "windy", "snow"), arrangements=2)
def fairytale_castle(k):
    X = k.X
    snow = k.weather == "snow"
    gc = ("#a6e070", "#6cbe44")
    if k.arr == 0:
        sky(k, 720, 640, 200)
        rainbow(k, X(560), 760, 420)
        k.far_hills(690, ["#c8eaa0", "#b4de8a"] if not snow else ["#eef4fa", "#e0e8f2"])
        hill = "#9ad86a" if not snow else "#f4f8fc"
        k.add("far", f'<path d="M{X(880)} 860 Q{X(1180)} 600 {X(1500)} 600 Q{X(1800)} 600 {X(2000)} 700 L{X(2000)} 900z" fill="{hill}"/>')
        k.add("mid", castle(k, X(1480), 640, 0.78))
        k.ground(840, gc)
        pc = "#f2dcb0" if not snow else "#e8eef6"
        k.add("far", f'<path d="M{X(1440)} 640 Q{X(1300)} 720 {X(1380)} 780 Q{X(1460)} 830 {X(1300)} 860 L{X(1380)} 860 Q{X(1540)} 820 {X(1460)} 770 Q{X(1400)} 720 {X(1520)} 640z" fill="{pc}"/>')
        k.add("ground", f'<path d="M{X(1300)} 855 Q{X(1100)} 900 {X(900)} 960 Q{X(780)} 1010 {X(820)} 1080 L{X(1060)} 1080 Q{X(1000)} 1010 {X(1120)} 960 Q{X(1260)} 905 {X(1400)} 855z" fill="{pc}"/>')
        k.add("mid", k.tree(X(130), 870, 1.05, "blossom" if not snow else "pine"))
        k.add("mid", k.tree(X(400), 840, 0.7, "round" if not snow else "pine"))
        if not snow:
            k.add("props", toadstool(X(300), 980, 0.9) + toadstool(X(380), 1000, 0.6, "#ff9a3a") + toadstool(X(1880), 1040, 1.0, "#a259ff"))
        sparkles(k, 10, X(1150) if not k.mirror else X(1830), X(1830) if not k.mirror else X(1150), 120, 560, "#fff8c0")
        fireworks(k, [(1180, 220, "#ff7ac6"), (850, 130, "#7ae0ff"), (560, 260, "#ffd23a")])
        front(k, k.bush(X(60), 1100, 1.1, berries="#ff7ac6"))
    else:
        sky(k, 720, 1300, 200)
        k.far_mountains(660, ("#c8d8f0", "#b0c4e8"), snowcap=True)
        k.far_trees(770, ("#6abb52", "#58a846") if not snow else ("#e2eaf4", "#d4dfec"))
        k.ground(830, gc)
        # moat in front of the castle
        mc = "#dff0ff" if snow else "#5ab8e8"
        k.add("ground", f'<path d="M{X(-40)} 880 Q{X(300)} 860 {X(620)} 890 Q{X(700)} 930 {X(560)} 960 Q{X(280)} 990 {X(-40)} 970z" fill="{mc}"/>'
                        f'<path d="M{X(60)} 900 Q{X(250)} 890 {X(420)} 905" stroke="#fff" stroke-width="5" fill="none" opacity="0.5"/>')
        k.add("mid", castle(k, X(250), 870, 0.92))
        # drawbridge
        k.add("props", G(X(250), 870, '<path d="M-56 0 L56 0 L70 70 L-70 70z" fill="#c8844a"/>' + "".join(f'<path d="M{-60 + i * 24} 0 L{-66 + i * 28} 70" stroke="#a0603a" stroke-width="3"/>' for i in range(6)), 0.92))
        if not snow:
            swan(k, X(480), 935, 0.5)
            ripples(k, X(400), 930, 2, 60)
        k.add("props", mushroom_house(k, X(1680), 960, 0.9))
        k.add("props", toadstool(X(1480), 990, 0.8) + toadstool(X(1880), 1020, 0.7, "#a259ff"))
        k.add("mid", k.tree(X(1880), 820, 0.8, "blossom" if not snow else "pine"))
        sparkles(k, 8, X(40) if not k.mirror else X(560), X(560) if not k.mirror else X(40), 100, 520, "#fff8c0")
        fireworks(k, [(520, 150, "#ff7ac6"), (900, 250, "#7ae0ff"), (1200, 120, "#ffd23a")])
    k.butterflies(3)
    if k.night:
        k.fireflies(12)


# ============================================================================================ construction site
def tower_crane(k, x, base, s=1.0, flip=False, jib=640):
    """lattice mast, jib pointing left (toward the middle), trolley and hook load moving"""
    tid, hid = k.id("tc"), k.id("tc")
    yel, dk = "#ffc21e", "#e8a010"
    H = 760
    mast = (f'<rect x="-26" y="{-H}" width="52" height="{H}" fill="none" stroke="{yel}" stroke-width="8"/>'
            + "".join(f'<path d="M-26 {-i * 52} L26 {-(i + 1) * 52} M26 {-i * 52} L-26 {-(i + 1) * 52}" stroke="{yel}" stroke-width="4"/>' for i in range(int(H / 52))))
    j = (f'<path d="M30 {-H - 10} H{-jib} M30 {-H - 50} H-180 M-150 {-H - 50} L{-jib} {-H - 14}" stroke="{yel}" stroke-width="8" stroke-linecap="round"/>'
         + "".join(f'<path d="M{-i * 40} {-H - 10} L{-i * 40 - 20} {-H - 46 + i * 1.2:.0f}" stroke="{yel}" stroke-width="4"/>' for i in range(int(jib / 40) - 1))
         + f'<path d="M26 {-H - 10} H220 M26 {-H - 50} H190" stroke="{yel}" stroke-width="8" stroke-linecap="round"/>'
         f'<rect x="150" y="{-H - 6}" width="80" height="70" rx="8" fill="#8a94a8"/><rect x="160" y="{-H + 4}" width="60" height="18" fill="#6a7488"/>'
         f'<path d="M0 {-H - 120} L-20 {-H - 10} M0 {-H - 120} L20 {-H - 10}" stroke="{dk}" stroke-width="8"/>'
         f'<path d="M0 {-H - 120} L{-jib + 20} {-H - 12} M0 {-H - 120} L200 {-H - 10}" stroke="#6a6a7a" stroke-width="3"/>'
         f'<rect x="-20" y="{-H + 10}" width="70" height="60" rx="10" fill="#ff8a3a"/><rect x="-10" y="{-H + 20}" width="40" height="30" rx="6" fill="#cfeeff"/>')
    trolley = (f'<g id="{tid}"><rect x="-22" y="{-H - 2}" width="44" height="20" rx="4" fill="#5a6a7a"/>'
               f'<g id="{hid}"><path d="M-6 {-H + 18} V{-H + 280} M6 {-H + 18} V{-H + 280}" stroke="#4a4a5a" stroke-width="3"/>'
               f'<path d="M0 {-H + 280} q-14 14 0 26" stroke="#4a4a5a" stroke-width="6" fill="none"/>'
               f'<path d="M0 {-H + 300} L-70 {-H + 350} M0 {-H + 300} L70 {-H + 350}" stroke="#4a4a5a" stroke-width="3"/>'
               f'<rect x="-110" y="{-H + 348}" width="220" height="36" rx="6" fill="#ff7a3a"/><rect x="-110" y="{-H + 360}" width="220" height="8" fill="#d85a1a"/></g></g>')
    pos = -jib * 0.6
    body = mast + j + f'<g transform="translate({pos:.0f} 0)">{trolley}</g>' + shadow(80, 0, 0.12)
    beacon = k.id("bc")
    body += f'<circle id="{beacon}" cx="0" cy="{-H - 124}" r="10" fill="#ff4a3a"/>'
    blink(k, f"#{beacon}", 0.7)
    yoyo(k, f"#{tid}", {"x": jib * 0.3}, 3.2)
    yoyo(k, f"#{hid}", {"y": -150}, 2.4, 0.8)
    return G(x, base, body, s, flip)


def scaffold_building(k, x0, base, w, floors=4):
    """concrete frame under construction with scaffolding and a green safety net"""
    fh = 120
    out = ""
    for f in range(floors):
        y = base - (f + 1) * fh
        out += f'<rect x="{x0:.0f}" y="{y:.0f}" width="{w}" height="18" fill="#c8ccd8"/>'
        for c in range(4):
            out += f'<rect x="{x0 + 14 + c * (w - 42) / 3:.0f}" y="{y + 18:.0f}" width="16" height="{fh - 18}" fill="#d8dce6"/>'
        if f < floors - 1:
            out += f'<rect x="{x0 + 40:.0f}" y="{y + 40:.0f}" width="{w - 80}" height="{fh - 50}" fill="#e8b87a" opacity="0.5"/>'
    top = base - floors * fh
    # scaffolding on the front
    sc = f'<rect x="{x0 - 30:.0f}" y="{top - 40:.0f}" width="{w + 60}" height="{floors * fh + 40}" fill="#6ac06a" opacity="0.22"/>'
    for c in range(5):
        sx = x0 - 20 + c * (w + 40) / 4
        sc += f'<rect x="{sx - 4:.0f}" y="{top - 40:.0f}" width="8" height="{floors * fh + 40}" fill="#4a6a9a"/>'
    for f in range(floors + 1):
        yy = base - f * fh
        sc += f'<rect x="{x0 - 30:.0f}" y="{yy - 8:.0f}" width="{w + 60}" height="10" fill="#c8844a"/>'
        if f < floors:
            sc += f'<path d="M{x0 - 20:.0f} {yy:.0f} L{x0 - 20 + (w + 40) / 4:.0f} {yy - fh:.0f}" stroke="#4a6a9a" stroke-width="4"/>'
    occlude(k, x0 - 30, x0 + w + 30, top - 40)
    return out + sc


def digger(k, x, base, s=1.0, flip=False, col="#ffc21e"):
    aid, bid = k.id("dg"), k.id("dg")
    dk = mix(col, "#000000", 0.2)
    body = (f'<rect x="-150" y="-60" width="300" height="56" rx="28" fill="#3a3f52"/>' + "".join(f'<circle cx="{cx}" cy="-32" r="18" fill="#6a7088"/>' for cx in (-110, -55, 0, 55, 110))
            + f'<rect x="-130" y="-170" width="230" height="110" rx="16" fill="{col}"/><rect x="-130" y="-120" width="230" height="16" fill="{dk}"/>'
            f'<rect x="-100" y="-270" width="120" height="110" rx="14" fill="{col}"/><rect x="-86" y="-256" width="90" height="70" rx="10" fill="#cfeeff"/>'
            f'<circle cx="-40" cy="-280" r="10" fill="#ff8a3a"/>'
            f'<g id="{aid}"><path d="M60 -160 L220 -330 L250 -310 L100 -140z" fill="{col}"/><circle cx="80" cy="-150" r="16" fill="{dk}"/>'
            f'<g id="{bid}"><path d="M236 -320 L300 -170 L272 -160 L214 -306z" fill="{col}"/>'
            f'<path d="M280 -180 Q340 -170 340 -110 L280 -110 Q262 -140 280 -180z" fill="#6a7088"/>'
            + "".join(f'<path d="M{286 + i * 18} -110 l6 14 l6 -14z" fill="#6a7088"/>' for i in range(3)) + '</g></g>' + shadow(160, 0, 0.12))
    swing(k, f"#{aid}", 6, 1.8, "80 -150", 0, a0=-14)
    swing(k, f"#{bid}", 10, 1.8, "230 -315", 0.4, a0=-18)
    return G(x, base, body, s, flip)


def dirt_pile(x, base, w=300, h=120, col="#c88a5a"):
    return (f'<path d="M{x - w / 2:.0f} {base} Q{x - w * 0.2:.0f} {base - h * 1.1:.0f} {x:.0f} {base - h:.0f} Q{x + w * 0.25:.0f} {base - h * 1.05:.0f} {x + w / 2:.0f} {base}z" fill="{col}"/>'
            f'<path d="M{x - w * 0.2:.0f} {base - h * 0.7:.0f} Q{x:.0f} {base - h * 0.95:.0f} {x + w * 0.15:.0f} {base - h * 0.85:.0f}" stroke="#fff" stroke-width="6" fill="none" opacity="0.25"/>'
            + "".join(f'<circle cx="{x + dx:.0f}" cy="{base - dy:.0f}" r="7" fill="{mix(col, "#000000", 0.2)}"/>' for dx, dy in ((-60, 30), (20, 60), (70, 20), (-10, 20))))


def cone(x, base, s=1.0):
    return G(x, base, '<path d="M-14 -70 L14 -70 L30 0 L-30 0z" fill="#ff7a2a"/><path d="M-11 -54 L11 -54 L15 -36 L-15 -36z" fill="#fff"/><rect x="-38" y="-8" width="76" height="12" rx="4" fill="#ff7a2a"/>', s)


def barrier(k, x0, x1, y):
    out = ""
    lids = []
    for x in range(int(x0), int(x1), 190):
        out += (f'<rect x="{x}" y="{y - 70}" width="170" height="26" rx="6" fill="#fff"/>'
                + "".join(f'<path d="M{x + 10 + i * 34} {y - 70} l18 0 l-18 26 l-18 0z" fill="#ff4a3a"/>' for i in range(5))
                + f'<rect x="{x + 10}" y="{y - 44}" width="10" height="44" fill="#8a8a9a"/><rect x="{x + 150}" y="{y - 44}" width="10" height="44" fill="#8a8a9a"/>')
        lid = k.id("wl")
        lids.append(lid)
        k.add("lights", f'<circle id="{lid}" cx="{x + 15}" cy="{y - 78}" r="9" fill="#ffb02a"/>' + (f'<circle cx="{x + 15}" cy="{y - 78}" r="30" fill="{glow(k, "#ffb02a", 0.6)}"/>' if k.night else ""))
    for i, lid in enumerate(lids):
        blink(k, f"#{lid}", 0.8, 0.2, (i % 2) * 0.4)
    return out


def mixer_truck(k, x, base, s=1.0, flip=False):
    did, wc = k.id("mx"), k.id("wh")
    stripes = "".join(f'<path d="M{-160 + i * 50} -120 l40 -110" stroke="#ff7a3a" stroke-width="22" stroke-linecap="round"/>' for i in range(8))
    k.defs_add(f'<clipPath id="{did}c"><ellipse cx="-40" cy="-175" rx="150" ry="78"/></clipPath>')
    body = (f'<rect x="-250" y="-90" width="500" height="40" rx="10" fill="#5a6a7a"/>'
            f'<ellipse cx="-40" cy="-175" rx="150" ry="78" fill="#e8ecf4"/>'
            f'<g clip-path="url(#{did}c)"><g id="{did}">{stripes}</g></g>'
            f'<ellipse cx="-40" cy="-175" rx="150" ry="78" fill="none" stroke="#b8c0d0" stroke-width="6"/>'
            f'<path d="M-200 -160 L-240 -120 L-200 -110z" fill="#8a94a8"/>'
            f'<path d="M140 -50 L140 -200 Q140 -220 160 -220 L220 -220 Q250 -220 258 -190 L270 -120 Q280 -110 280 -90 L280 -50z" fill="#ff5a5f"/>'
            f'<path d="M172 -206 L222 -206 Q238 -206 242 -190 L250 -140 L172 -140z" fill="#cfeeff"/>'
            + wheel(-170, -40, 34, wc) + wheel(-80, -40, 34, wc) + wheel(200, -40, 34, wc) + shadow(260, 0, 0.12))
    k.anim(lambda st, t0, t1: st.tw(f"#{did}", {"x": -100, "duration": 1.2, "repeat": rep(t0, t1, 1.2), "ease": "none"}, t0))
    return G(x, base, body, s, flip)


def dump_truck_svg(wc, col="#ffc21e"):
    return (shadow(170) + f'<path d="M-170 -60 L-150 -170 L60 -170 L70 -60z" fill="{col}"/><path d="M-150 -170 L60 -170 L56 -150 L-146 -150z" fill="{mix(col, "#000000", 0.15)}"/>'
            + dirt_pile(-50, -164, 200, 50) +
            f'<path d="M80 -40 L80 -150 Q80 -164 94 -164 L140 -164 Q160 -164 166 -140 L176 -90 Q184 -84 184 -70 L184 -40z" fill="#ff8a3a"/>'
            f'<path d="M100 -150 L140 -150 Q150 -150 154 -136 L160 -104 L100 -104z" fill="#cfeeff"/><rect x="-176" y="-62" width="360" height="24" rx="8" fill="#5a6a7a"/>'
            + wheel(-120, -26, 30, wc) + wheel(-50, -26, 30, wc) + wheel(130, -26, 30, wc))


def house_frame(k, x, base, s=1.0):
    snow = False
    out = '<rect x="-200" y="-14" width="400" height="18" fill="#c8ccd8"/>'
    for i in range(9):
        out += f'<rect x="{-196 + i * 48}" y="-260" width="14" height="250" fill="#e8b46a"/>'
    out += '<rect x="-204" y="-272" width="408" height="16" fill="#d8a45a"/><rect x="-204" y="-140" width="408" height="12" fill="#d8a45a"/>'
    out += '<path d="M-220 -268 L0 -430 L220 -268" stroke="#d8a45a" stroke-width="16" fill="none" stroke-linejoin="round"/>'
    out += "".join(f'<path d="M{-180 + i * 60} -268 L{-180 + i * 60} {-268 - (160 - abs(-180 + i * 60) * 0.73):.0f}" stroke="#e8b46a" stroke-width="10"/>' for i in range(7))
    out += '<path d="M-196 -10 L-100 -256 M100 -256 L196 -10" stroke="#d8a45a" stroke-width="8"/>'
    out += '<rect x="-40" y="-130" width="80" height="120" fill="none" stroke="#c8844a" stroke-width="6"/>'
    out += "".join(f'<rect x="{150 + (i % 3) * 30}" y="{-30 - (i // 3) * 22}" width="28" height="20" rx="3" fill="#e8643a"/>' for i in range(9))
    return G(x, base, out, s)


@theme("construction_site", times=("morning", "day", "sunset"), weathers=("clear", "cloudy", "windy"), arrangements=2)
def construction_site(k):
    X = k.X
    dirt = ("#e8c08a", "#d0a070")
    if k.arr == 0:
        sky(k, 740, 900, 170)
        far_city(k, 700, ("#c4d0ec", "#d4def4"))
        k.add("far", f'<rect x="0" y="690" width="1920" height="140" fill="#b8d890"/>')
        k.ground(820, dirt, flowers=False, wave=10)
        k.add("ground", "".join(f'<path d="M{x} 1080 Q{x + 120} 940 {x + 420} 880" stroke="#c89a68" stroke-width="18" fill="none" stroke-dasharray="20 14" opacity="0.6"/>' for x in (300, 1000)))
        k.add("mid", scaffold_building(k, left(k, 20, 420), 860, 420, 5))
        k.add("mid", barrier(k, 480, 1440, 850))
        k.add("props", tower_crane(k, X(1760), 900, 0.95, k.mirror))
        k.add("props", digger(k, X(1630), 1000, 0.72, not k.mirror))
        k.add("props", dirt_pile(X(1880), 1030, 260, 110))
        k.add("props", cone(X(500), 990) + cone(X(1420), 1010) + cone(X(560), 1050, 0.8))
        k.add("props", "".join(f'<rect x="{X(260) - 70 + (i % 3) * 48:.0f}" y="{1030 - (i // 3) * 30}" width="44" height="28" rx="4" fill="#e8643a"/>' for i in range(8)))
    else:
        sky(k, 740, 1300, 180)
        k.far_hills(690, ["#c8e8a0", "#b0dc88"])
        far_town(k, 790)
        k.add("far", tower_crane(k, X(1100), 790, 0.45, not k.mirror, 500))
        k.ground(830, dirt, flowers=False, wave=10)
        k.add("ground", f'<rect x="0" y="826" width="1920" height="40" fill="#8a909e"/>' + kerb(866, 8, "#c8bca8"))
        wc = k.id("wh")
        mover(k, dump_truck_svg(wc), 860, -1, 7.5, 5.0, wheels=wc, s=0.7, layer="mid")
        k.add("props", mixer_truck(k, X(255), 990, 0.86, k.mirror))
        k.add("props", house_frame(k, X(1660), 960, 1.0))
        k.add("props", barrier(k, 1420 if not k.mirror else 120, 1880 if not k.mirror else 500, 1060))
        k.add("props", cone(X(560), 1010) + cone(X(1400), 990, 0.9))
        k.add("props", G(X(620), 1060, '<path d="M-60 -60 L60 -60 L40 0 L-40 0z" fill="#3a8ac8"/><path d="M-60 -60 L-110 -20" stroke="#5a5a6a" stroke-width="8"/><circle cx="60" cy="-6" r="20" fill="#2a2a3a"/>', 0.8, k.mirror) if False else "")
    k.butterflies(1)


# ============================================================================================ fire station
def fire_station_building(k, x, base, w=540, open_door=True):
    """x = left edge (theme coords). Red brick station with two arched garage doors and a hose tower with a bell."""
    xl = left(k, x, w)
    h = 420
    top = base - h
    snow = k.weather == "snow"
    brick = "#e8574f"
    out = (f'<rect x="{xl:.0f}" y="{top:.0f}" width="{w}" height="{h}" fill="{brick}"/><rect x="{xl + w - 30:.0f}" y="{top:.0f}" width="30" height="{h}" fill="#000" opacity="0.07"/>'
           + "".join(f'<rect x="{xl + 8 + (r % 2) * 30 + c * 60:.0f}" y="{top + 14 + r * 26:.0f}" width="44" height="6" rx="3" fill="#d8443c" opacity="0.6"/>' for r in range(15) for c in range(int(w / 60)) if (r * 7 + c * 3) % 5 == 0)
           + f'<rect x="{xl - 14:.0f}" y="{top - 24:.0f}" width="{w + 28}" height="30" rx="10" fill="#fff4e4"/>' + (snowcap(xl - 14, top - 24, w + 28) if snow else ""))
    # tower on the left side (towards the middle when not mirrored)
    tx = xl + 70 if not k.mirror else xl + w - 70
    out += (f'<rect x="{tx - 60:.0f}" y="{top - 200:.0f}" width="120" height="200" fill="{brick}"/><rect x="{tx - 74:.0f}" y="{top - 214:.0f}" width="148" height="22" rx="8" fill="#fff4e4"/>'
            + bell_tower(k, tx, top - 210, 100))
    out += clock(k, tx, top - 100, 36, "#fff4e4")
    # emblem
    ex = xl + w / 2 + (40 if not k.mirror else -40)
    out += (f'<circle cx="{ex:.0f}" cy="{top + 70:.0f}" r="44" fill="#ffd23a"/><circle cx="{ex:.0f}" cy="{top + 70:.0f}" r="34" fill="#ff8a2a"/>'
            f'<path d="M{ex:.0f} {top + 44:.0f} Q{ex + 26:.0f} {top + 70:.0f} {ex + 12:.0f} {top + 94:.0f} Q{ex + 4:.0f} {top + 80:.0f} {ex:.0f} {top + 94:.0f} Q{ex - 4:.0f} {top + 80:.0f} {ex - 12:.0f} {top + 94:.0f} Q{ex - 26:.0f} {top + 70:.0f} {ex:.0f} {top + 44:.0f}z" fill="#fff4b0"/>')
    # doors
    dw = 170
    d0 = xl + 140 if not k.mirror else xl + 40
    beacon_ids = []
    for i in range(2):
        dx = d0 + i * (dw + 30)
        out += f'<path d="M{dx:.0f} {base} V{base - 190} Q{dx + dw / 2:.0f} {base - 250} {dx + dw:.0f} {base - 190} V{base}z" fill="#fff4e4"/>'
        if open_door and i == 0:
            cx = dx + dw / 2
            out += (f'<path d="M{dx + 10:.0f} {base} V{base - 186} Q{cx:.0f} {base - 238} {dx + dw - 10:.0f} {base - 186} V{base}z" fill="#3a2a3a"/>'
                    f'<rect x="{cx - 72:.0f}" y="{base - 170:.0f}" width="144" height="150" rx="16" fill="#ff3b3b"/><rect x="{cx - 60:.0f}" y="{base - 158:.0f}" width="120" height="56" rx="10" fill="#cfeeff"/>'
                    f'<rect x="{cx - 66:.0f}" y="{base - 80:.0f}" width="132" height="20" rx="6" fill="#d8d8e8"/>'
                    f'<circle cx="{cx - 50:.0f}" cy="{base - 44:.0f}" r="12" fill="#fff6a0"/><circle cx="{cx + 50:.0f}" cy="{base - 44:.0f}" r="12" fill="#fff6a0"/>'
                    f'<rect x="{cx - 76:.0f}" y="{base - 22:.0f}" width="22" height="22" rx="4" fill="#2a2a3a"/><rect x="{cx + 54:.0f}" y="{base - 22:.0f}" width="22" height="22" rx="4" fill="#2a2a3a"/>')
            b1, b2 = k.id("bk"), k.id("bk")
            beacon_ids = [b1, b2]
            k.add("lights", f'<circle id="{b1}" cx="{cx - 30:.0f}" cy="{base - 178:.0f}" r="10" fill="#ff3a3a"/><circle id="{b2}" cx="{cx + 30:.0f}" cy="{base - 178:.0f}" r="10" fill="#4aa8ff"/>'
                            + (f'<circle cx="{cx:.0f}" cy="{base - 100:.0f}" r="110" fill="{glow(k, "#ffd8a0", 0.35)}"/>' if k.night else ""))
        else:
            out += (f'<path d="M{dx + 10:.0f} {base} V{base - 186} Q{dx + dw / 2:.0f} {base - 238} {dx + dw - 10:.0f} {base - 186} V{base}z" fill="#ff8a7a"/>'
                    + "".join(f'<rect x="{dx + 10:.0f}" y="{base - 180 + r * 36:.0f}" width="{dw - 20}" height="4" fill="#e8643a"/>' for r in range(5))
                    + "".join(window(k, dx + 22 + c * 46, base - 168, 34, 26, lit=True, sill=False) for c in range(3)))
    for wx in range(int(xl + 40 if k.mirror else xl + 150), int(xl + w - 90 if not k.mirror else xl + w - 190), 110):
        out += window(k, wx, top + 130, 60, 70, lit=k.rnd.random() < 0.7)
    occlude(k, xl, xl + w, top - 30)
    occlude(k, tx - 74, tx + 74, top - 350)
    if beacon_ids:
        k.anim(lambda st, t0, t1: (st.tw(f"#{beacon_ids[0]}", {"opacity": 0.15, "duration": 0.25, "yoyo": True, "repeat": rep(t0, t1, 0.25), "ease": "none"}, t0),
                                   st.tw(f"#{beacon_ids[1]}", {"opacity": 0.15, "duration": 0.25, "yoyo": True, "repeat": rep(t0, t1, 0.25), "ease": "none"}, t0 + 0.25)))
    return out


def fire_engine(k, x, base, s=1.0, flip=False, ladder_up=True):
    lid, wc = k.id("lad"), k.id("wh")
    b1, b2 = k.id("bk"), k.id("bk")
    red, dk = "#ff3b3b", "#d82a2a"
    body = (f'<rect x="-260" y="-150" width="420" height="110" rx="14" fill="{red}"/><rect x="-260" y="-100" width="420" height="14" fill="#fff4e4"/>'
            f'<path d="M160 -40 L160 -200 Q160 -220 180 -220 L230 -220 Q256 -220 264 -196 L280 -120 Q292 -112 292 -92 L292 -40z" fill="{red}"/>'
            f'<path d="M184 -206 L232 -206 Q246 -206 250 -192 L262 -140 L184 -140z" fill="#cfeeff"/>'
            + "".join(f'<rect x="{-240 + i * 100}" y="-140" width="80" height="34" rx="6" fill="{dk}"/>' for i in range(4))
            + f'<circle cx="-200" cy="-70" r="22" fill="#ffd23a"/><circle cx="-200" cy="-70" r="10" fill="#d8a020"/>'
            f'<rect x="-270" y="-46" width="570" height="18" rx="8" fill="#c8ccd8"/><ellipse cx="286" cy="-80" rx="8" ry="12" fill="#fff6a0"/>'
            f'<g id="{lid}"><rect x="-250" y="-178" width="400" height="16" rx="6" fill="#d8dce6"/><rect x="-250" y="-206" width="400" height="16" rx="6" fill="#d8dce6"/>'
            + "".join(f'<rect x="{-240 + i * 36}" y="-200" width="8" height="34" fill="#b8c0d0"/>' for i in range(11)) + '</g>'
            f'<rect x="100" y="-180" width="60" height="30" rx="6" fill="#8a94a8"/>'
            + wheel(-170, -40, 40, wc) + wheel(-80, -40, 40, wc) + wheel(200, -40, 40, wc) + shadow(290, 0, 0.12))
    k.add("lights", G(x, base, f'<circle id="{b1}" cx="190" cy="-228" r="12" fill="#ff3a3a"/><circle id="{b2}" cx="236" cy="-228" r="12" fill="#4aa8ff"/>'
                               + (f'<circle cx="212" cy="-228" r="70" fill="{glow(k, "#ff6a8a", 0.5)}"/><circle cx="290" cy="-80" r="40" fill="{glow(k, "#fff6a0", 0.7)}"/>' if k.night else ""), s, flip))
    k.anim(lambda st, t0, t1: (st.tw(f"#{b1}", {"opacity": 0.15, "duration": 0.25, "yoyo": True, "repeat": rep(t0, t1, 0.25), "ease": "none"}, t0),
                               st.tw(f"#{b2}", {"opacity": 0.15, "duration": 0.25, "yoyo": True, "repeat": rep(t0, t1, 0.25), "ease": "none"}, t0 + 0.25)))
    if ladder_up:
        def lad(st, t0, t1):
            t = t0 + 0.5
            st.tw(f"#{lid}", {"rotation": 0, "svgOrigin": "140 -190"}, t0, "set")
            while t < t1:
                st.tw(f"#{lid}", {"rotation": 28, "svgOrigin": "140 -190", "duration": 2.0, "ease": "sine.inOut"}, t)
                st.tw(f"#{lid}", {"rotation": 0, "svgOrigin": "140 -190", "duration": 2.0, "ease": "sine.inOut"}, t + 3.5)
                t += 7.0
        k.anim(lad)
    return G(x, base, body, s, flip)


def water_spray(k, x, y, flip=False, s=1.0):
    """hose on the ground squirting an arc of water (dashes flow) into a puddle"""
    if k.weather == "snow":
        return ""
    jid = k.id("ws")
    d = -1 if flip else 1
    out = (f'<path d="M{x:.0f} {y:.0f} q{-60 * d * s:.0f} 10 {-120 * d * s:.0f} 0" stroke="#e8423a" stroke-width="10" fill="none"/>'
           f'<path id="{jid}" d="M{x:.0f} {y - 10:.0f} Q{x + 120 * d * s:.0f} {y - 260 * s:.0f} {x + 260 * d * s:.0f} {y + 20:.0f}" stroke="#bfeaff" stroke-width="10" fill="none" stroke-linecap="round" stroke-dasharray="22 12" opacity="0.9"/>'
           f'<ellipse cx="{x + 260 * d * s:.0f}" cy="{y + 24:.0f}" rx="70" ry="12" fill="#8ad0f4" opacity="0.7"/>')
    k.anim(lambda st, t0, t1: st.tw(f"#{jid}", {"strokeDashoffset": -34 * 3 * (t1 - t0 + 1), "duration": t1 - t0 + 1, "ease": "none"}, t0))
    return out


@theme("fire_station", weathers=("clear", "cloudy", "windy", "rain", "snow"), arrangements=2)
def fire_station(k):
    X = k.X
    snow = k.weather == "snow"
    if k.arr == 0:
        sky(k, 720, 760, 170)
        far_town(k, 780)
        k.far_hills(760, ["#a6d878", "#94cc68"] if not snow else ["#eef4fa", "#e0e8f2"], 1)
        k.add("ground", pavement(k, 830, ("#ece4d8", "#ddd0bc")))
        k.add("ground", f'<path d="M{left(k, 1400, 520)} 830 H{left(k, 1400, 520) + 520} L{left(k, 1400, 520) + 560} 1080 H{left(k, 1400, 520) - 40}z" fill="#d8d0c4" opacity="0.8"/>')
        if k.weather == "rain":
            k.puddles(850)
        k.add("mid", fire_station_building(k, 1380, 840, 560, True))
        flag_on_pole(k, X(1300), 830, 400, "#ff3b3b", "#ffd23a", layer="mid", emblem="flame")
        k.add("props", hydrant(X(470), 960) + tree(k, X(150), 900, 0.95, "round"))
        k.add("props", lamp(k, X(330), 930, 1.0))
        k.add("props", cone(X(560), 1000, 0.8))
        if not snow and k.weather != "rain":
            k.add("props", water_spray(k, X(430), 950, k.mirror, 0.9))
        front(k, k.bush(X(40), 1100, 1.0, berries="#ff4a6a"))
    else:
        sky(k, 720, 900, 160)
        k.far_hills(680, ["#c0e49a", "#a8d888"] if not snow else ["#eef4fa", "#e0e8f2"])
        k.far_trees(780, ("#6abb52", "#58a846") if not snow else ("#e2eaf4", "#d4dfec"))
        k.ground(830, ("#a6e070", "#6cbe44"))
        k.add("ground", pavement(k, 880, ("#ece4d8", "#ddd0bc")))
        k.add("mid", fire_station_building(k, 1450, 880, 520, False))
        k.add("props", fire_engine(k, X(250), 990, 0.88, k.mirror))
        k.add("props", hydrant(X(1420), 980, 0.9) + cone(X(560), 1010, 0.8) + cone(X(1360), 1040, 0.7))
        k.add("props", G(X(1860), 1000, '<circle r="38" fill="#ff3b3b"/><circle r="26" fill="#ffd23a" opacity="0.5"/><path d="M-60 -40 Q-10 -60 0 -38" stroke="#e8423a" stroke-width="8" fill="none"/>', 0.0) if False else "")
        if k.weather == "rain":
            k.puddles(890)
    k.butterflies(1)


# ============================================================================================ garden party
def lantern(k, x, y, col, s=1.0, layer="props"):
    lid = k.id("lt")
    body = (f'<g id="{lid}"><path d="M0 0 v16" stroke="#6a5a5a" stroke-width="3"/><rect x="-12" y="14" width="24" height="8" rx="3" fill="#6a5a6a"/>'
            f'<ellipse cx="0" cy="48" rx="26" ry="32" fill="{col}"/>' + "".join(f'<path d="M{dx} 20 Q{dx * 1.6} 48 {dx} 76" stroke="#fff" stroke-width="2" fill="none" opacity="0.5"/>' for dx in (-12, 0, 12))
            + f'<rect x="-10" y="76" width="20" height="8" rx="3" fill="#6a5a6a"/></g>')
    k.add(layer, G(x, y, body, s))
    if k.night:
        gid = k.id("lt")
        k.add("lights", G(x, y, f'<g id="{gid}"><ellipse cx="0" cy="48" rx="26" ry="32" fill="{mix(col, "#fff6c0", 0.45)}"/><circle cx="0" cy="48" r="70" fill="{glow(k, col, 0.6)}"/></g>', s))
        swing(k, f"#{gid}", 6, 1.5, "0 0", k.rnd.uniform(0, 1))
    swing(k, f"#{lid}", 6, 1.5, "0 0", k.rnd.uniform(0, 1)) if not k.night else None


def lantern_string(k, x0, y0, x1, y1, sag, n, cols=("#ff7ac6", "#ffd23a", "#7ae0ff", "#ff8a3a", "#a8f07a")):
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + sag * 2
    k.add("props", f'<path d="M{x0:.0f} {y0:.0f} Q{mx:.0f} {my:.0f} {x1:.0f} {y1:.0f}" fill="none" stroke="#6a5a5a" stroke-width="3"/>')
    for i in range(n):
        t = (i + 0.5) / n
        x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1
        y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1
        lantern(k, x, y, cols[i % len(cols)], 0.8)


def picnic_table(k, x, base, s=1.0, flip=False):
    cids = [k.id("cf") for _ in range(3)]
    body = (f'<path d="M-170 -110 L-200 0 M170 -110 L200 0 M-150 -110 L-100 0 M150 -110 L100 0" stroke="#a0703a" stroke-width="14" stroke-linecap="round"/>'
            f'<rect x="-200" y="-130" width="400" height="26" rx="8" fill="#c8844a"/>'
            f'<path d="M-210 -130 L210 -130 L200 -70 Q0 -50 -200 -70z" fill="#fff"/>'
            + "".join(f'<rect x="{-200 + i * 40}" y="-130" width="20" height="62" fill="#ff7a8a" opacity="0.8"/>' for i in range(0, 10, 2))
            + f'<path d="M-200 -70 Q0 -50 200 -70" stroke="#ff7a8a" stroke-width="6" fill="none"/>'
            # cake
            f'<rect x="-120" y="-200" width="120" height="70" rx="12" fill="#ff9ad0"/><rect x="-104" y="-240" width="88" height="44" rx="10" fill="#fff4f8"/>'
            f'<path d="M-120 -186 Q-105 -174 -90 -186 Q-75 -174 -60 -186 Q-45 -174 -30 -186 Q-15 -174 0 -186" stroke="#fff" stroke-width="8" fill="none"/>'
            + "".join(f'<rect x="{-90 + i * 26}" y="-268" width="8" height="28" rx="3" fill="{BRIGHT[i]}"/><g id="{cids[i]}"><path d="M{-86 + i * 26} -286 q8 10 0 16 q-8 -6 0 -16z" fill="#ffb400"/></g>' for i in range(3))
            # jug + cups
            + f'<path d="M50 -130 L50 -200 Q50 -214 64 -214 L96 -214 Q110 -214 110 -200 L110 -130z" fill="#fff6a0" opacity="0.85"/><path d="M110 -196 q22 0 22 20 q0 20 -22 20" stroke="#fff" stroke-width="6" fill="none"/>'
            f'<rect x="50" y="-186" width="60" height="56" fill="#ffd23a" opacity="0.7"/>'
            + "".join(f'<path d="M{140 + i * 30} -130 l-4 -34 h26 l-4 34z" fill="{c}"/>' for i, c in enumerate(("#7ae0ff", "#ff7ac6")))
            + shadow(220, 0, 0.1))
    for i, cid in enumerate(cids):
        yoyo(k, f"#{cid}", {"scaleY": 1.35, "scaleX": 0.8, "transformOrigin": "50% 100%"}, 0.15, i * 0.05)
    if k.night:
        k.add("lights", G(x, base, '<circle cx="-60" cy="-280" r="70" fill="' + glow(k, "#ffd27a", 0.6) + '"/>', s, flip))
    return G(x, base, body, s, flip)


def party_tent(k, x, base, s=1.0):
    cls = k.id("pt")
    hw = 230
    sc = "".join(f'<g class="{cls}"><path d="M{-hw - 20 + i * 46} -380 h46 q0 30 -23 30 q-23 0 -23 -30z" fill="{("#ff7ac6", "#ffffff")[i % 2]}"/></g>' for i in range(11))
    roof = f'<path d="M{-hw - 30} -380 L0 -520 L{hw + 30} -380z" fill="#ff7ac6"/>' + "".join(
        f'<path d="M0 -520 L{-hw - 30 + i * (2 * hw + 60) / 8:.0f} -380 L{-hw - 30 + (i + 1) * (2 * hw + 60) / 8:.0f} -380z" fill="#fff"/>' for i in range(1, 8, 2))
    if k.weather == "snow":
        roof += f'<path d="M{-hw - 30} -386 L0 -526 L{hw + 30} -386 L{hw} -392 L0 -500 L{-hw} -392z" fill="#fff"/>'
    body = (f'<path d="M{-hw} 0 V-380 M{hw} 0 V-380" stroke="#e8e0f0" stroke-width="14"/>'
            f'<path d="M{-hw} -380 Q{-hw - 40} -200 {-hw + 10} -60" stroke="#ffb0d8" stroke-width="30" fill="none" stroke-linecap="round"/>'
            f'<path d="M{hw} -380 Q{hw + 40} -200 {hw - 10} -60" stroke="#ffb0d8" stroke-width="30" fill="none" stroke-linecap="round"/>'
            f'<rect x="-150" y="-120" width="300" height="22" rx="8" fill="#c8844a"/><path d="M-160 -120 L160 -120 L150 -50 L-150 -50z" fill="#fff"/>'
            f'<path d="M-150 0 L-140 -50 M150 0 L140 -50" stroke="#a0703a" stroke-width="10"/>'
            + "".join(f'<circle cx="{-110 + i * 55}" cy="-140" r="20" fill="{BRIGHT[i]}"/><rect x="{-122 + i * 55}" y="-136" width="24" height="16" rx="4" fill="#fff"/>' for i in range(5))
            + roof + sc + shadow(hw + 20, 0, 0.1))
    flutter(k, cls, 6, 0.6)
    pennant(k, x, base - 520 * s, "#ffd23a", s, "props")
    occlude(k, x - hw * s, x + hw * s, base - 520 * s)
    if k.night:
        k.add("lights", G(x, base, f'<ellipse cx="0" cy="-200" rx="{hw}" ry="220" fill="{glow(k, "#ffd8a0", 0.5)}"/>'
                                   + "".join(f'<circle cx="{-hw + i * hw / 5:.0f}" cy="{-350 + abs(i - 5) * 4}" r="7" fill="#fffbe0"/>' for i in range(11)), s))
    return G(x, base, body, s)


def pinwheel(k, x, base, col1="#ff5a5f", col2="#ffd23a", s=1.0):
    pid = k.id("pw")
    blades = "".join(f'<path d="M0 0 L0 -40 Q26 -30 0 0z" fill="{(col1, col2)[i % 2]}" transform="rotate({i * 90})"/>' for i in range(4))
    k.add("props", G(x, base, f'<rect x="-3" y="-150" width="6" height="150" fill="#8ab060"/><g transform="translate(0 -150)"><g id="{pid}">{blades}</g><circle r="6" fill="#fff"/></g>', s))
    spin(k, f"#{pid}", 300 if k.weather == "windy" else 160, "0 0")


def picnic_blanket(k, x, y, s=1.0):
    out = f'<path d="M-230 -20 L230 -20 L280 60 L-280 60z" fill="#ff7a8a"/>'
    for i in range(1, 8, 2):
        out += f'<path d="M{-230 + i * 57.5:.0f} -20 L{-230 + (i + 1) * 57.5:.0f} -20 L{-280 + (i + 1) * 70:.0f} 60 L{-280 + i * 70:.0f} 60z" fill="#fff" opacity="0.6"/>'
    out += '<path d="M-255 20 L255 20" stroke="#fff" stroke-width="16" opacity="0.6"/>'
    # basket
    out += ('<path d="M60 -10 L180 -10 L170 -80 L70 -80z" fill="#d8a060"/>' + "".join(f'<path d="M{70 + i * 20} -80 L{66 + i * 21} -10" stroke="#b8803a" stroke-width="4"/>' for i in range(6))
            + '<path d="M80 -80 Q120 -140 160 -80" stroke="#b8803a" stroke-width="8" fill="none"/><path d="M70 -84 L170 -84 L150 -100 L90 -100z" fill="#ff5a5f"/>')
    # sandwiches + apples
    out += ('<path d="M-160 0 L-90 0 L-125 -40z" fill="#ffe0a0"/><path d="M-156 -6 L-94 -6" stroke="#7ad048" stroke-width="6"/>'
            '<path d="M-80 10 L-20 10 L-50 -26z" fill="#ffe0a0"/><circle cx="10" cy="0" r="16" fill="#ff4a4a"/><circle cx="40" cy="6" r="14" fill="#7ad048"/>')
    return G(x, y, out, s)


def gnome(x, base, s=1.0, hat="#ff4a5a"):
    return G(x, base, '<ellipse cx="0" cy="-40" rx="34" ry="40" fill="#4a8af4"/><circle cx="0" cy="-90" r="24" fill="#ffd8b8"/><path d="M-30 -100 L0 -170 L30 -100z" fill="' + hat + '"/>'
             '<path d="M-24 -86 Q0 -30 24 -86 Q12 -70 0 -72 Q-12 -70 -24 -86z" fill="#fff"/><circle cx="0" cy="-88" r="7" fill="#ff9a8a"/>'
             '<ellipse cx="-14" cy="-2" rx="14" ry="7" fill="#6a4a3a"/><ellipse cx="14" cy="-2" rx="14" ry="7" fill="#6a4a3a"/>', s)


@theme("garden_party", weathers=("clear", "cloudy", "windy"), arrangements=2)
def garden_party(k):
    X = k.X
    if k.arr == 0:
        sky(k, 720, 960, 150)
        k.far_hills(680)
        k.add("mid", k.house(X(1400) if not k.mirror else X(1780), 420, 0.9))
        k.ground(830, ("#a6e070", "#6cbe44"))
        k.add("mid", "".join(k.bush(X(x), 830, 0.9, col=("#4fae3c", "#5fbf4a", "#68c850")) for x in range(60, 1300, 170)))
        k.add("mid", k.tree(X(130), 900, 1.05, "apple"))
        k.add("mid", k.tree(X(1820), 900, 1.0, "round"))
        bunting(k, X(180), 480, X(1740), 480, 32, layer="props")
        lantern_string(k, X(180), 530, X(1740), 530, 40, 7)
        k.add("props", picnic_table(k, X(330), 990, 0.95, k.mirror))
        for i, (dx, c) in enumerate(((0, "#ff5a5f"), (50, "#ffbf00"), (-40, "#1f8fff"), (20, "#a259ff"))):
            balloon(k, X(520) + dx, 520 - i * 40 + (i % 2) * 30, c, 0.75, 360 + i * 40)
        k.add("props", gnome(X(1500), 990, 0.9) + gnome(X(1580), 1010, 0.75, "#2fb84a"))
        pinwheel(k, X(1680), 1030, "#ff5a5f", "#ffd23a")
        pinwheel(k, X(1740), 1050, "#1f8fff", "#2fb84a", 0.85)
        front(k, k.bush(X(1880), 1100, 1.0, berries="#ff6f91"))
    else:
        sky(k, 720, 900, 170)
        k.far_hills(690, ["#c8eaa0", "#b4de8a"])
        k.far_trees(780)
        k.ground(830, ("#a6e070", "#6cbe44"))
        k.add("mid", k.fence(790, 0, 1920, "#ffe6f0", "#f0c8d8"))
        k.add("mid", k.tree(X(90), 870, 0.95, "blossom"))
        k.add("props", party_tent(k, X(1650), 970, 0.95))
        k.add("props", picnic_blanket(k, X(300), 1010, 1.0))
        bunting(k, X(150), 520, X(1430), 500, 40)
        string_lights(k, X(150), 470, X(1430), 450, 25)
        for i, x in enumerate((420, 470, 520)):
            pinwheel(k, X(x), 960 + i * 18, BRIGHT[i * 2 % 7], BRIGHT[(i * 2 + 1) % 7], 0.8)
        for i, (dx, c) in enumerate(((0, "#ff7ac6"), (60, "#ffd23a"), (-50, "#7ae0ff"))):
            balloon(k, X(1400) + dx, 560 - i * 50, c, 0.75, 300 + i * 60)
        k.add("props", gnome(X(1880), 1040, 0.8))
    k.butterflies(3)
    if k.night:
        k.fireflies(14)
