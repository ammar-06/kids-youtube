"""Water theme pack for bgkit. Each theme: several times of day, weathers and 2 arrangements (each also mirrored).

    beach             sand, rolling waves and foam, palms, umbrella, bouncing ball, crab, sailboat / rocks, lifeguard hut, dolphin
    harbour           stone quay, moored boats rocking, buoy, gull / boardwalk, colourful houses across the water, tug boat
    lighthouse_coast  grassy headland with a big lighthouse (beam sweeps) / sandy cove with a lighthouse on a rock island
    island            small tropical island: palms, tiki hut, volcano on the horizon / raft, whale spouting, treasure flag
    arctic            ice shelf, igloo, penguins waddling, ice floes, aurora at night / ice cliff, seal on a floe
    snowy_village     snowy cottages with smoking chimneys, snowman, pines / frozen pond, church tower, robins
    under_sea         seabed, seaweed, coral, fish, bubbles, light rays, jellyfish, treasure chest / ship wreck, octopus, turtle
    coral_reef        colourful rocky reef, anemone with clownfish, turtle, manta ray, fish schools
    pool              swimming pool: floats bobbing, diving board, cabana, string lights / water slide, fountain jets
    lake_dock         wooden dock, rowboat, ducks, reeds, jumping fish / shore with pier, campfire, canoe

Mirroring: every drawing is made in the theme's own layout and handed to put(), which wraps it in a horizontal flip
when k.mirror is set (same effect as k.X(x) on every x, and the drawings themselves are flipped too).
"""
import math
import bgkit
from bgkit import mix, grad, rgrad, wave_path

FLIP = '<g transform="matrix(-1 0 0 1 1920 0)">'
WIN = "#ffd86a"


# ============================================================================================ plumbing
def put(k, layer, svg):
    """add svg drawn in the un-mirrored layout; mirrored layouts flip it around the screen centre"""
    if svg:
        k.add(layer, f'{FLIP}{svg}</g>' if k.mirror else svg)


def rep(t0, t1, d):
    return int((t1 - t0) / d) + 1


def yoyo(k, gid, props, d, delay=0.0, ease="sine.inOut"):
    def fn(st, t0, t1):
        st.tw(f"#{gid}", dict(props, duration=d, yoyo=True, repeat=rep(t0, t1, d), ease=ease), t0 + delay)
    k.anim(fn)


def swing(k, gid, ang, origin, d, delay=0.0):
    """rock between -ang and +ang around origin (in the element's own coordinates)"""
    def fn(st, t0, t1):
        st.tw(f"#{gid}", {"rotation": -ang, "svgOrigin": origin}, t0, "set")
        st.tw(f"#{gid}", {"rotation": ang, "svgOrigin": origin, "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "sine.inOut"}, t0 + delay)
    k.anim(fn)


def cross(k, gid, dx, d, phase=0.0, dy=0.0):
    """move by (dx, dy) over d seconds, then jump back and repeat; starts `phase` of the way along"""
    def fn(st, t0, t1):
        st.tw(f"#{gid}", {"x": dx * phase, "y": dy * phase}, t0, "set")
        st.tw(f"#{gid}", {"x": dx, "y": dy, "duration": d * (1 - phase), "ease": "none"}, t0)
        t = t0 + d * (1 - phase)
        while t < t1:
            st.tw(f"#{gid}", {"x": 0, "y": 0}, t, "set")
            st.tw(f"#{gid}", {"x": dx, "y": dy, "duration": d, "ease": "none"}, t)
            t += d
    k.anim(fn)


def patrol(k, gid, fid, dist, d, pause=0.6, phase=0.0):
    """walk/swim back and forth over dist px; fid (inner group) is flipped to face the way it goes"""
    def fn(st, t0, t1):
        st.tw(f"#{gid}", {"x": 0}, t0, "set")
        st.tw(f"#{fid}", {"scaleX": 1, "transformOrigin": "50% 50%"}, t0, "set")
        t, i = t0 - phase * (d + pause), 0
        while t < t1:
            if t + d > t0:
                st.tw(f"#{fid}", {"scaleX": 1 if i % 2 == 0 else -1, "transformOrigin": "50% 50%"}, max(t, t0), "set")
                st.tw(f"#{gid}", {"x": dist if i % 2 == 0 else 0, "duration": d, "ease": "sine.inOut"}, t)
            t += d + pause
            i += 1
    k.anim(fn)


def twinkle(k, ids, lo=0.15, base=0.6):
    def fn(st, t0, t1):
        for i, sid in enumerate(ids):
            d = base + (i % 5) * 0.17
            st.tw(f"#{sid}", {"opacity": lo, "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "sine.inOut"}, t0 + (i % 7) * 0.13)
    k.anim(fn)


def sparkle(x, y, r, col="#fff", sid=None, op=0.9):
    i = f' id="{sid}"' if sid else ""
    return (f'<path{i} d="M{x:.0f} {y - r:.0f} Q{x + r * 0.18:.0f} {y - r * 0.18:.0f} {x + r:.0f} {y:.0f} Q{x + r * 0.18:.0f} {y + r * 0.18:.0f} {x:.0f} {y + r:.0f} '
            f'Q{x - r * 0.18:.0f} {y + r * 0.18:.0f} {x - r:.0f} {y:.0f} Q{x - r * 0.18:.0f} {y - r * 0.18:.0f} {x:.0f} {y - r:.0f}z" fill="{col}" opacity="{op}"/>')


def dull(k):
    return k.weather in ("cloudy", "rain", "snow")


# ============================================================================================ sea & shore
SEA = {"morning": ("#8ad6f2", "#45b2e2", "#2592cc"), "day": ("#62caf4", "#2ea6e4", "#1886ce"),
       "sunset": ("#e8a8b8", "#9a92d8", "#4e74c6"), "night": ("#3a5a9a", "#24427e", "#16306a")}
LAKE = {"morning": ("#9ad8e0", "#5ab8cc", "#3a98b4"), "day": ("#7ed0e4", "#44acd2", "#2a8cbc"),
        "sunset": ("#eab0b0", "#a294cc", "#5a74b6"), "night": ("#3a5a92", "#26447a", "#183268")}


def reflect_x(k):
    """x (un-mirrored layout) of the sun / moon the kit draws, or None"""
    return getattr(k, "orb_lx", None)          # set by k.sky(): wherever the sun / moon actually is (None in rain / cloud)


def sea(k, y, y2=1080, layer="far", pal=SEA, rows=5, glint=True, rdepth=None):
    cols = pal[k.time]
    if dull(k):
        cols = tuple(mix(c, "#90a6ba", 0.4) for c in cols)
    gid = k.id("sea")
    k.defs_add(grad(gid, list(cols)))
    out = f'<rect x="-20" y="{y}" width="1960" height="{y2 - y}" fill="url(#{gid})"/>'
    out += f'<rect x="-20" y="{y}" width="1960" height="5" fill="#ffffff" opacity="0.4"/>'
    wl = []
    for i in range(rows):
        f = (i + 0.5) / rows
        yy = y + 10 + (y2 - y - 30) * f ** 1.25
        w = 26 + 70 * f
        rid = k.id("wv")
        x = k.rnd.uniform(-200, 0)
        arcs = ""
        while x < 1960:
            arcs += f'<path d="M{x:.0f} {yy + k.rnd.uniform(-8, 8):.0f} q{w / 2:.0f} {-w * 0.2:.0f} {w:.0f} 0" fill="none" stroke="#ffffff" stroke-width="{2.5 + 3 * f:.1f}" stroke-linecap="round"/>'
            x += w * k.rnd.uniform(2.6, 4.6)
        out += f'<g id="{rid}" opacity="{0.3 + 0.3 * f:.2f}">{arcs}</g>'
        wl.append((rid, 16 + 40 * f, 1.5 + 0.35 * i))

    def waves(st, t0, t1):
        for i, (rid, dx, d) in enumerate(wl):
            st.tw(f"#{rid}", {"x": dx * (1 if i % 2 else -1), "opacity": 0.2, "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "sine.inOut"}, t0)
    k.anim(waves)
    put(k, layer, out)
    # reflection of the sun / moon, or sparkles in daylight
    rx = reflect_x(k)
    if rx is not None and glint and k.time != "day":
        col = {"morning": "#fff4d0", "sunset": "#ffe2a0", "night": "#fff6c8"}[k.time]
        pills, ids = "", []
        n = 7
        for i in range(n):
            f = i / (n - 1)
            yy = y + 8 + ((rdepth or y2) - y - 40) * 0.75 * f ** 1.2
            w = (180 - 90 * f) * (0.7 + 0.6 * k.rnd.random())
            pid = k.id("rf")
            ids.append(pid)
            pills += f'<rect id="{pid}" x="{rx - w / 2:.0f}" y="{yy:.0f}" width="{w:.0f}" height="{6 + 5 * f:.0f}" rx="5" fill="{col}" opacity="{0.75 - 0.35 * f:.2f}"/>'
        put(k, layer, f'<g opacity="{0.8 if k.night else 0.9}">{pills}</g>')     # on the water, behind boats and props

        def shimmer(st, t0, t1):
            for i, pid in enumerate(ids):
                d = 0.5 + (i % 3) * 0.2
                st.tw(f"#{pid}", {"scaleX": 0.6, "transformOrigin": "50% 50%", "opacity": 0.2, "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "sine.inOut"}, t0 + i * 0.09)
        k.anim(shimmer)
    elif glint and not dull(k) and not k.night:
        ids = []
        out = ""
        for i in range(9):
            sid = k.id("sp")
            ids.append(sid)
            out += sparkle(k.rnd.uniform(40, 1880), k.rnd.uniform(y + 20, y + ((rdepth or y2) - y) * 0.7), k.rnd.uniform(7, 13), sid=sid)
        put(k, layer, out)
        twinkle(k, ids, 0.0, 0.45)


def rain_ripples(k, y0, y1, n=10, layer="mid"):
    if k.weather != "rain":
        return
    ids = []
    out = ""
    for i in range(n):
        rid = k.id("rr")
        ids.append(rid)
        out += f'<ellipse id="{rid}" cx="{k.rnd.uniform(40, 1880):.0f}" cy="{k.rnd.uniform(y0, y1):.0f}" rx="6" ry="2" fill="none" stroke="#fff" stroke-width="2.5" opacity="0.7"/>'
    put(k, layer, out)

    def fn(st, t0, t1):
        for i, rid in enumerate(ids):
            d = 0.8 + (i % 4) * 0.15
            st.tw(f"#{rid}", {"attr": {"rx": 46, "ry": 9}, "opacity": 0, "duration": d, "repeat": rep(t0, t1, d), "ease": "power1.out"}, t0 + (i % 6) * 0.14)
    k.anim(fn)


def sand(k, y, cols=("#ffe8ae", "#f2c97e"), foam=True, amp=10, layer="ground", wet=True):
    """beach sand from y down, with the wash of foam sliding up and back along its edge"""
    gid = k.id("sd")
    k.defs_add(grad(gid, list(cols)))
    out = f'<path d="{wave_path(y, amp, 3, phase=k.rnd.uniform(0, 6))}" fill="url(#{gid})"/>'
    if wet:
        out += f'<path d="{wave_path(y + 2, amp, 3, phase=1.0, bottom=y + 40)}" fill="{mix(cols[1], "#b07a3a", 0.25)}" opacity="0.35"/>'
    dk = mix(cols[1], "#a06a2a", 0.35)
    for _ in range(140):
        xx, yy = k.rnd.uniform(0, 1920), k.rnd.uniform(y + 30, 1075)
        out += f'<circle cx="{xx:.0f}" cy="{yy:.0f}" r="{k.rnd.uniform(1.5, 3.5):.1f}" fill="{dk}" opacity="0.5"/>'
    put(k, layer, out)
    if foam:
        fid, fid2 = k.id("fo"), k.id("fo")
        sc = ""
        for i in range(25):
            x0 = -40 + i * 80
            sc += f" Q{x0 + 40} {y + 22} {x0 + 80} {y + 6}"
        band = f'M-40 {y - 16} L1960 {y - 16} L1960 {y + 6} L{-40 + 25 * 80} {y + 6}'
        # scallops drawn right-to-left along the bottom
        back_sc = ""
        for i in range(25, 0, -1):
            x0 = -40 + i * 80
            back_sc += f" Q{x0 - 40} {y + 24} {x0 - 80} {y + 6}"
        put(k, layer, f'<g id="{fid2}" opacity="0.55"><path d="M-40 {y - 30} q40 -10 80 0 ' + "q40 -10 80 0 " * 24
            + f'" fill="none" stroke="#ffffff" stroke-width="5" stroke-linecap="round"/></g>'
            f'<g id="{fid}"><path d="{band}{back_sc} L-40 {y + 6}z" fill="#ffffff" opacity="0.92"/>'
            f'<path d="M-40 {y - 10} L1960 {y - 10}" stroke="#d8f4ff" stroke-width="6" opacity="0.8"/></g>')
        k.anim(lambda st, t0, t1: st.tw(f"#{fid}", {"y": 16, "duration": 2.2, "yoyo": True, "repeat": rep(t0, t1, 2.2), "ease": "sine.inOut"}, t0))
        k.anim(lambda st, t0, t1: st.tw(f"#{fid2}", {"y": 14, "x": 40, "opacity": 0.15, "duration": 1.7, "yoyo": True, "repeat": rep(t0, t1, 1.7), "ease": "sine.inOut"}, t0))


def shells(k, n, y0, y1, avoid=True):
    out = ""
    cols = ("#ffb0c0", "#ffd0a0", "#ff9a7a", "#fff0e0", "#c8a8ff")
    for i in range(n):
        x = k.rnd.uniform(30, 1890)
        if avoid and 560 < x < 1360:
            continue
        y = k.rnd.uniform(y0, y1)
        c = cols[i % len(cols)]
        s = 0.5 + (y - y0) / max(1, y1 - y0) * 0.5
        kind = i % 3
        if kind == 0:
            body = f'<path d="M0 0 Q-26 -6 -20 -26 Q-10 -38 0 -34 Q10 -38 20 -26 Q26 -6 0 0z" fill="{c}"/><path d="M0 0 L-12 -28 M0 0 L0 -34 M0 0 L12 -28" stroke="#fff" stroke-width="3" opacity="0.7"/>'
        elif kind == 1:
            body = f'<circle r="16" cy="-14" fill="{c}"/><path d="M0 -14 m-10 0 a10 10 0 1 1 10 10 a6 6 0 1 1 -6 -6" fill="none" stroke="#fff" stroke-width="3" opacity="0.7"/>'
        else:
            body = star_shape(0, -14, 18, "#ff8a5a")
        out += f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">{body}</g>'
    return out


def star_shape(x, y, r, col):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.48
        pts.append(f"{x + rr * math.cos(a):.1f},{y + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{col}" stroke="{mix(col, "#ffffff", 0.3)}" stroke-width="4" stroke-linejoin="round"/>'


# ============================================================================================ boats
def sailboat(k, x, y, s=1.0, hull="#ff5a5f", sail=("#ffffff", "#ffe9a0"), flag="#ffd23a", rock=3.0):
    gid = k.id("sb")
    fl = k.id("fl")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gid}">'
           f'<rect x="-5" y="-300" width="10" height="290" fill="#8a5a34"/>'
           f'<path d="M10 -286 Q120 -150 130 -30 L10 -30z" fill="{sail[0]}"/><path d="M10 -286 Q70 -150 72 -30 L10 -30z" fill="#000" opacity="0.04"/>'
           f'<path d="M-10 -250 Q-80 -140 -96 -40 L-10 -40z" fill="{sail[1]}"/>'
           f'<g id="{fl}"><path d="M5 -300 L48 -288 L5 -276z" fill="{flag}"/></g>'
           f'<path d="M-150 -26 L160 -26 Q140 30 100 40 L-100 40 Q-140 30 -150 -26z" fill="{hull}"/>'
           f'<path d="M-146 -10 L156 -10" stroke="#fff" stroke-width="8"/>'
           + "".join(f'<circle cx="{cx}" cy="12" r="8" fill="#e8f6ff" stroke="#fff" stroke-width="3"/>' for cx in (-60, -10, 40))
           + '</g></g>')
    swing(k, gid, rock, "0 30", 2.2 + k.rnd.uniform(0, 0.8))
    yoyo(k, fl, {"scaleX": 0.6, "transformOrigin": "0% 50%"}, 0.35)
    return svg


def rowboat(k, x, y, s=1.0, col="#ff7a4a", inner="#c8865a", rock=3.0, oars=True, float_=True):
    gid = k.id("rb")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gid}">'
           + (f'<path d="M-60 -16 L-130 30 M60 -16 L130 30" stroke="#a87a4a" stroke-width="8" stroke-linecap="round"/>'
              f'<ellipse cx="-134" cy="32" rx="16" ry="7" fill="#a87a4a"/><ellipse cx="134" cy="32" rx="16" ry="7" fill="#a87a4a"/>' if oars else "")
           + f'<path d="M-150 -30 Q0 -14 150 -30 L120 22 Q0 40 -120 22z" fill="{inner}"/>'
           f'<path d="M-160 -34 Q0 -2 160 -34 Q150 20 112 32 Q0 50 -112 32 Q-150 20 -160 -34z" fill="{col}"/>'
           f'<path d="M-154 -22 Q0 8 154 -22" fill="none" stroke="#fff" stroke-width="7" opacity="0.8"/>'
           f'<rect x="-30" y="-22" width="60" height="10" rx="4" fill="#8a5a34"/></g></g>')
    if float_:
        swing(k, gid, rock, "0 30", 1.9 + k.rnd.uniform(0, 0.8))
        yoyo(k, gid, {"y": -6}, 1.3 + k.rnd.uniform(0, 0.4))
    return svg


def fishing_boat(k, x, y, s=1.0, hull="#2f7fd8", cabin="#fff4e0", trim="#ffd23a", rock=2.0):
    gid = k.id("fb")
    win = WIN if k.night else "#bfe6ff"
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gid}">'
           f'<rect x="56" y="-330" width="10" height="250" fill="#6a4a3a"/><path d="M61 -300 L-80 -96" stroke="#6a4a3a" stroke-width="4"/>'
           f'<path d="M61 -300 L150 -110" stroke="#6a4a3a" stroke-width="4"/><path d="M61 -280 L130 -150 L90 -110z" fill="#7ac8a0" opacity="0.7"/>'
           f'<rect x="-120" y="-150" width="130" height="90" rx="12" fill="{cabin}"/><path d="M-130 -150 L20 -150 L10 -172 L-120 -172z" fill="{trim}"/>'
           f'<rect x="-104" y="-134" width="40" height="34" rx="6" fill="{win}"/><rect x="-54" y="-134" width="40" height="34" rx="6" fill="{win}"/>'
           f'<rect x="-30" y="-196" width="20" height="30" fill="#5a5a6a"/>'
           f'<path d="M-200 -70 L210 -70 Q190 0 150 20 L-150 20 Q-190 0 -200 -70z" fill="{hull}"/>'
           f'<path d="M-196 -54 L206 -54" stroke="#fff" stroke-width="10"/>'
           f'<circle cx="120" cy="-24" r="20" fill="none" stroke="#ff5a5f" stroke-width="9"/><circle cx="120" cy="-24" r="20" fill="none" stroke="#fff" stroke-width="9" stroke-dasharray="10.5 10.5"/>'
           f'</g></g>')
    swing(k, gid, rock, "0 10", 2.6 + k.rnd.uniform(0, 0.8))
    if k.night:
        put(k, "lights", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-104" y="-134" width="90" height="34" rx="6" fill="{WIN}" opacity="0.5"/>'
                         f'<circle cx="-60" cy="-117" r="90" fill="{WIN}" opacity="0.14"/><circle cx="61" cy="-330" r="9" fill="#ff6a5a"/><circle cx="61" cy="-330" r="26" fill="#ff6a5a" opacity="0.25"/></g>')
    return svg


def far_sail(k, x, y, s=0.5, d=60.0, col="#ffffff", hull="#ff7a5a"):
    """a small sailboat on the horizon drifting slowly across"""
    gid, bid = k.id("fs"), k.id("fsb")
    put(k, "far", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gid}"><g id="{bid}">'
                  f'<rect x="-3" y="-150" width="6" height="140" fill="#7a5a44"/><path d="M6 -144 Q70 -70 76 -14 L6 -14z" fill="{col}"/>'
                  f'<path d="M-6 -120 Q-46 -70 -54 -18 L-6 -18z" fill="#ffe9a0"/>'
                  f'<path d="M-80 -12 L86 -12 Q70 16 50 20 L-50 20 Q-70 16 -80 -12z" fill="{hull}"/></g></g></g>')
    k.anim(lambda st, t0, t1: st.tw(f"#{gid}", {"x": 30 * (t1 - t0) / s / 6, "duration": t1 - t0, "ease": "none"}, t0))
    swing(k, bid, 3, "0 10", 1.8)


def lighthouse(k, x, y, s=1.0, beam=None):
    """striped lighthouse, base centre at (x, y); its lamp sweeps a beam at night / dusk / in grey weather"""
    cid = k.id("lhc")
    glass = "#fff2a0" if (k.night or k.time == "sunset") else "#cdeeff"
    tower = "M-70 0 L-46 -400 L46 -400 L70 0z"
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><clipPath id="{cid}"><path d="{tower}"/></clipPath>'
           f'<path d="{tower}" fill="#fbfbff"/><g clip-path="url(#{cid})">'
           + "".join(f'<rect x="-80" y="{y0}" width="160" height="70" fill="#e8463e"/>' for y0 in (-90, -240, -380))
           + f'<path d="M24 0 L18 -410 L80 -410 L80 0z" fill="#1a2a4a" opacity="0.1"/></g>'
           f'<path d="M-20 0 L-20 -44 Q0 -64 20 -44 L20 0z" fill="#5a6a8a"/>'
           f'<rect x="-11" y="-200" width="22" height="30" rx="11" fill="{glass if k.night else "#5a6a8a"}"/>'
           f'<rect x="-9" y="-320" width="18" height="26" rx="9" fill="{glass if k.night else "#5a6a8a"}"/>'
           f'<rect x="-66" y="-414" width="132" height="16" rx="6" fill="#3a4a6a"/>'
           + "".join(f'<rect x="{xx}" y="-438" width="5" height="26" fill="#3a4a6a"/>' for xx in range(-60, 64, 16))
           + f'<rect x="-64" y="-440" width="128" height="6" rx="3" fill="#3a4a6a"/>'
           f'<rect x="-36" y="-482" width="72" height="62" rx="6" fill="{glass}"/>'
           f'<path d="M-12 -482 v62 M12 -482 v62" stroke="#3a4a6a" stroke-width="4"/>'
           f'<path d="M-48 -480 Q0 -548 48 -480z" fill="#e8463e"/><circle cy="-542" r="9" fill="#3a4a6a"/><path d="M0 -551 v-24" stroke="#3a4a6a" stroke-width="4"/></g>')
    if beam is None:
        beam = k.night or k.time == "sunset" or dull(k)
    lx, ly = x, y - 451 * s
    if beam:
        bid, gid, glow = k.id("lb"), k.id("lbg"), k.id("lgl")
        k.defs_add(f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff6c0" stop-opacity="0.75"/>'
                   f'<stop offset="1" stop-color="#fff6c0" stop-opacity="0"/></linearGradient>')
        L = 1100 * s + 300
        put(k, "lights", f'<g transform="translate({lx:.0f} {ly:.0f})"><circle id="{glow}" r="{70 * s:.0f}" fill="#fff6c0" opacity="0.5"/>'
                         f'<g id="{bid}"><path d="M0 {-14 * s:.0f} L{L:.0f} {-130 * s - 40:.0f} L{L:.0f} {130 * s + 40:.0f} L0 {14 * s:.0f}z" fill="url(#{gid})"/></g>'
                         f'<circle r="{22 * s:.0f}" fill="#fffbe0"/></g>')

        def sweep(st, t0, t1):
            st.tw(f"#{bid}", {"scaleX": 1, "svgOrigin": "0 0"}, t0, "set")
            st.tw(f"#{bid}", {"scaleX": -1, "svgOrigin": "0 0", "duration": 2.4, "yoyo": True, "repeat": rep(t0, t1, 2.4), "ease": "sine.inOut"}, t0)
            st.tw(f"#{glow}", {"scale": 1.6, "opacity": 0.85, "transformOrigin": "50% 50%", "duration": 1.2, "yoyo": True, "repeat": rep(t0, t1, 1.2), "ease": "sine.inOut"}, t0 + 1.2)
        k.anim(sweep)
    else:
        gl = k.id("lgl")
        put(k, "props", f'<g transform="translate({lx:.0f} {ly:.0f})"><g id="{gl}">{sparkle(-14 * s, -10 * s, 16 * s)}</g></g>')
        yoyo(k, gl, {"opacity": 0.0}, 0.8)
    return svg


# ============================================================================================ beach props
def umbrella(k, x, y, s=1.0, cols=("#ff5a5f", "#ffffff")):
    cid = k.id("um")
    a, b = cols
    can = (f'<path d="M-230 -300 Q0 -480 230 -300z" fill="{a}"/><path d="M-140 -300 Q-20 -470 -46 -300z M46 -300 Q20 -470 140 -300z" fill="{b}"/>'
           f'<path d="M-230 -300 Q-196 -280 -162 -300 Q-128 -280 -92 -300 Q-58 -280 -22 -300 Q12 -280 46 -300 Q80 -280 114 -300 Q148 -280 182 -300 Q206 -282 230 -300" fill="none" stroke="{mix(a, "#000000", 0.2)}" stroke-width="6"/>'
           f'<circle cy="-396" r="10" fill="{a}"/>')
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><ellipse cx="40" cy="6" rx="200" ry="26" fill="#c89a5a" opacity="0.35"/>'
           f'<rect x="-6" y="-390" width="12" height="400" rx="5" fill="#f4f4f4"/><g id="{cid}">{can}</g></g>')
    swing(k, cid, 2.0 if k.weather != "windy" else 5, "0 -300", 1.4)
    return svg


def towel(x, y, s=1.0, cols=("#4aa8ff", "#ffffff")):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-170 -36 L150 -36 L180 36 L-150 36z" fill="{cols[0]}"/>'
            + "".join(f'<path d="M{-170 + o} -36 L{-150 + o} 36" stroke="{cols[1]}" stroke-width="16" opacity="0.7"/>' for o in (40, 110, 180, 250))
            + '</g>')


def beach_ball(k, x, y, s=1.0, bounce=110, d=0.6, spin=160):
    bid, rid, sh = k.id("bb"), k.id("bbr"), k.id("bbs")
    segs = "".join(f'<path d="M0 0 L{48 * math.cos(math.radians(a)):.1f} {48 * math.sin(math.radians(a)):.1f} A48 48 0 0 1 {48 * math.cos(math.radians(a + 60)):.1f} {48 * math.sin(math.radians(a + 60)):.1f}z" fill="{c}"/>'
                   for a, c in zip(range(0, 360, 60), ("#ff5a5f", "#ffffff", "#ffd23a", "#ffffff", "#4aa8ff", "#ffffff")))
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><ellipse id="{sh}" cx="0" cy="0" rx="44" ry="10" fill="#000" opacity="0.15"/>'
           f'<g id="{bid}"><g transform="translate(0 -48)"><g id="{rid}">{segs}<circle r="10" fill="#fff"/></g>'
           f'<ellipse cx="-16" cy="-20" rx="14" ry="9" fill="#fff" opacity="0.5"/></g></g></g>')

    def fn(st, t0, t1):
        st.tw(f"#{bid}", {"y": -bounce, "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "power1.out"}, t0)
        st.tw(f"#{sh}", {"scale": 0.5, "opacity": 0.06, "transformOrigin": "50% 50%", "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "power1.out"}, t0)
        st.tw(f"#{rid}", {"rotation": spin * (t1 - t0), "svgOrigin": "0 0", "duration": t1 - t0, "ease": "none"}, t0)
    k.anim(fn)
    return svg


def crab(k, x, y, s=1.0, walk=160, col="#ff4a3a"):
    gid, cl, cr = k.id("cb"), k.id("cbl"), k.id("cbr")
    dk = mix(col, "#000000", 0.18)
    body = ("".join(f'<path d="M{sg * 40} 20 L{sg * 86} 54 M{sg * 30} 28 L{sg * 66} 64 M{sg * 20} 32 L{sg * 44} 70" stroke="{dk}" stroke-width="8" stroke-linecap="round"/>' for sg in (-1, 1))
            + f'<g id="{cl}"><path d="M-50 -6 L-78 -46" stroke="{dk}" stroke-width="10"/><path d="M-80 -50 Q-112 -70 -96 -92 L-80 -66 L-70 -86 Q-54 -66 -80 -50z" fill="{col}"/></g>'
            f'<g id="{cr}"><path d="M50 -6 L78 -46" stroke="{dk}" stroke-width="10"/><path d="M80 -50 Q112 -70 96 -92 L80 -66 L70 -86 Q54 -66 80 -50z" fill="{col}"/></g>'
            f'<ellipse cx="0" cy="12" rx="66" ry="40" fill="{col}"/><ellipse cx="-16" cy="-4" rx="26" ry="12" fill="#fff" opacity="0.3"/>'
            f'<path d="M-14 -22 L-18 -48 M14 -22 L18 -48" stroke="{dk}" stroke-width="6"/>'
            f'<circle cx="-18" cy="-52" r="12" fill="#fff"/><circle cx="18" cy="-52" r="12" fill="#fff"/><circle cx="-16" cy="-52" r="6" fill="#1a1a2a"/>'
            f'<circle cx="20" cy="-52" r="6" fill="#1a1a2a"/><path d="M-16 20 Q0 32 16 20" stroke="#8a1a14" stroke-width="5" fill="none" stroke-linecap="round"/>')
    svg = f'<g transform="translate({x:.0f} {y - 74 * s:.0f}) scale({s:.2f})"><g id="{gid}">{body}</g></g>'

    def fn(st, t0, t1):
        d = 2.4
        st.tw(f"#{gid}", {"x": walk, "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "sine.inOut"}, t0)
        st.tw(f"#{gid}", {"y": -6, "duration": 0.15, "yoyo": True, "repeat": rep(t0, t1, 0.15), "ease": "sine.inOut"}, t0)
        st.tw(f"#{cl}", {"rotation": -18, "svgOrigin": "-50 -6", "duration": 0.3, "yoyo": True, "repeat": rep(t0, t1, 0.3), "ease": "sine.inOut"}, t0)
        st.tw(f"#{cr}", {"rotation": 18, "svgOrigin": "50 -6", "duration": 0.3, "yoyo": True, "repeat": rep(t0, t1, 0.3), "ease": "sine.inOut"}, t0 + 0.15)
    k.anim(fn)
    return svg


def sandcastle(k, x, y, s=1.0):
    sd, dk, lt = "#f2c37a", "#d9a058", "#ffe0a8"
    fl = k.id("scf")

    def tower(cx, w, top):
        cren = "".join(f'<rect x="{cx - w / 2 + j * w / 4 + w / 16:.0f}" y="{top - 20}" width="{w / 8:.0f}" height="22" fill="{sd}"/>' for j in range(4))
        return (f'<rect x="{cx - w / 2}" y="{top}" width="{w}" height="{-top}" rx="6" fill="{sd}"/>{cren}'
                f'<rect x="{cx - w / 2}" y="{top}" width="{w / 3:.0f}" height="{-top}" fill="{lt}" opacity="0.5"/>')
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><ellipse cx="0" cy="0" rx="190" ry="24" fill="#c89a5a" opacity="0.35"/>'
            f'<path d="M-180 0 Q0 -70 180 0z" fill="{sd}"/>{tower(-110, 80, -110)}{tower(110, 80, -110)}{tower(0, 120, -180)}'
            f'<path d="M-16 0 v-40 a16 16 0 0 1 32 0 v40z" fill="{dk}"/><rect x="-6" y="-150" width="12" height="20" rx="6" fill="{dk}"/>'
            f'<rect x="-3" y="-280" width="6" height="110" fill="#8a5a3a"/><g id="{fl}"><path d="M3 -280 l60 18 l-60 18z" fill="#ff5a5f"/></g></g>'), fl


def bucket(x, y, s=1.0, col="#ff5a5f", rim="#ff8a8a"):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-46 -90 Q0 -150 46 -90" fill="none" stroke="#ffd23a" stroke-width="7"/>'
            f'<path d="M-46 -90 L46 -90 L36 0 L-36 0z" fill="{col}"/><rect x="-50" y="-98" width="100" height="18" rx="8" fill="{rim}"/>'
            f'<g transform="translate(70 0) rotate(20)"><rect x="-5" y="-110" width="10" height="80" rx="4" fill="#4aa8ff"/><path d="M-22 -34 L22 -34 L16 6 Q0 16 -16 6z" fill="#4aa8ff"/></g></g>')


def rocks(x, y, s=1.0, cols=("#9a8aa8", "#7e6e92", "#b4a6c2"), weed=True):
    a, b, c = cols
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-180 0 Q-200 -90 -120 -130 Q-60 -170 0 -140 Q40 -190 110 -150 Q190 -110 190 0z" fill="{a}"/>'
            f'<path d="M20 0 Q40 -100 110 -140 Q190 -110 190 0z" fill="{b}"/><path d="M-150 -60 Q-120 -120 -60 -130" fill="none" stroke="{c}" stroke-width="14" stroke-linecap="round"/>'
            + (f'<path d="M-180 0 Q-150 -30 -100 -20 Q-60 -40 -10 -14 Q40 -30 80 -10 Q140 -26 190 0z" fill="#4aa86a"/>' if weed else "")
            + '</g>')


def splash(k, x, y, s=1.0, delay=0.0, period=2.6):
    """spray of white drops thrown up by a wave hitting rocks"""
    ids = []
    out = f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">'
    for i in range(7):
        sid = k.id("spl")
        ids.append((sid, (i - 3) * 28, -120 - 50 * (1 - abs(i - 3) / 3)))
        out += f'<circle id="{sid}" cx="0" cy="0" r="{12 + (3 - abs(i - 3)) * 4}" fill="#ffffff" opacity="0"/>'
    out += '</g>'

    def fn(st, t0, t1):
        t = t0 + delay
        while t < t1:
            for sid, dx, dy in ids:
                st.tw(f"#{sid}", {"x": 0, "y": 0, "opacity": 0.95, "scale": 0.6, "transformOrigin": "50% 50%"}, t, "set")
                st.tw(f"#{sid}", {"x": dx, "y": dy, "scale": 1.2, "duration": 0.55, "ease": "power2.out"}, t)
                st.tw(f"#{sid}", {"y": dy * 0.4, "opacity": 0, "duration": 0.6, "ease": "power1.in"}, t + 0.55)
            t += period
    k.anim(fn)
    return out


def dolphin(k, x, y, s=1.0, period=4.2, delay=0.4):
    """jumps out of the sea in an arc now and then (clipped at the water line y)"""
    cid, gid, rid = k.id("dcl"), k.id("dl"), k.id("dlr")
    body = (f'<path d="M-90 10 Q-40 -40 40 -30 Q80 -26 100 -6 L120 -4 Q104 6 96 4 Q60 22 -10 20 Q-50 20 -90 10z" fill="#6a9ad8"/>'
            f'<path d="M-70 12 Q-10 10 60 4 Q60 18 -10 20 Q-50 20 -70 12z" fill="#dceeff"/>'
            f'<path d="M-10 -32 Q0 -66 24 -70 Q14 -48 18 -30z" fill="#5a8ac8"/><path d="M-90 10 L-124 -14 Q-112 6 -126 30z" fill="#5a8ac8"/>'
            f'<circle cx="66" cy="-12" r="5" fill="#1a1a2a"/><path d="M80 2 Q90 4 96 0" stroke="#3a5a8a" stroke-width="3" fill="none"/>')
    put(k, "far", f'<clipPath id="{cid}"><rect x="-20" y="0" width="1960" height="{y:.0f}"/></clipPath><g clip-path="url(#{cid})">'
                  f'<g transform="translate({x:.0f} {y + 40:.0f}) scale({s:.2f})"><g id="{gid}"><g id="{rid}">{body}</g></g></g></g>')
    sp = splash(k, x + 230 * s, y + 6, 0.45 * s, delay + 1.25, period)
    put(k, "far", sp)

    def fn(st, t0, t1):
        t = t0 + delay
        while t < t1:
            st.tw(f"#{gid}", {"x": 0, "y": 0}, t, "set")
            st.tw(f"#{rid}", {"rotation": -40, "svgOrigin": "0 0"}, t, "set")
            st.tw(f"#{gid}", {"x": 260, "duration": 1.3, "ease": "none"}, t)
            st.tw(f"#{gid}", {"y": -170, "duration": 0.65, "ease": "power1.out"}, t)
            st.tw(f"#{gid}", {"y": 0, "duration": 0.65, "ease": "power1.in"}, t + 0.65)
            st.tw(f"#{rid}", {"rotation": 45, "svgOrigin": "0 0", "duration": 1.3, "ease": "none"}, t)
            t += period
    k.anim(fn)


def palm_island(x, y, s=1.0, sand_c="#f6d896", leaf="#3a9a4a"):
    """small far island with palms, sitting on the horizon"""
    pl = "".join(f'<g transform="translate({px} {-40 - abs(px) * 0.2:.0f}) rotate({px * 0.1:.0f})"><path d="M-4 0 Q-10 -60 4 -110 L10 -110 Q2 -60 4 0z" fill="#a8743e"/>'
                 + "".join(f'<path d="M7 -110 Q{7 + 30 * math.cos(a):.0f} {-130 + 22 * math.sin(a):.0f} {7 + 60 * math.cos(a):.0f} {-104 + 40 * math.sin(a):.0f} Q{7 + 24 * math.cos(a):.0f} {-110 + 10 * math.sin(a):.0f} 7 -110z" fill="{leaf}"/>' for a in (-2.8, -2.1, -1.4, -0.7, 0, 0.6))
                 + '</g>' for px in (-30, 40))
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">{pl}<path d="M-200 6 Q-120 -50 0 -54 Q120 -50 200 6z" fill="{sand_c}"/>'
            f'<path d="M-130 -20 Q-60 -70 10 -60 Q90 -60 120 -24z" fill="#6ac45a"/><path d="M-210 6 L210 6" stroke="#ffffff" stroke-width="6" opacity="0.6" stroke-linecap="round"/></g>')


def lifeguard_hut(k, x, y, s=1.0):
    fl = k.id("lgf")
    win = WIN if k.night else "#bfe6ff"
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><ellipse cx="0" cy="4" rx="150" ry="22" fill="#c89a5a" opacity="0.35"/>'
           f'<path d="M-90 0 L-70 -240 M90 0 L70 -240 M-80 -120 L80 -120" stroke="#f4f4f4" stroke-width="14" stroke-linecap="round"/>'
           f'<path d="M-84 -120 L74 -230 M84 -120 L-74 -230" stroke="#e4e4e4" stroke-width="8"/>'
           f'<path d="M110 0 L60 -240" stroke="#c8865a" stroke-width="10"/>' + "".join(f'<path d="M{110 - j * 10} {-j * 48} h-34" stroke="#c8865a" stroke-width="8"/>' for j in range(1, 5))
           + f'<rect x="-110" y="-250" width="220" height="20" rx="6" fill="#f4f4f4"/>'
           f'<rect x="-90" y="-390" width="180" height="140" rx="10" fill="#ff5a5f"/><rect x="-90" y="-330" width="180" height="22" fill="#fff"/>'
           f'<rect x="-60" y="-378" width="120" height="44" rx="8" fill="{win}"/>'
           f'<path d="M-120 -386 L0 -450 L120 -386z" fill="#fff"/><path d="M-120 -386 L0 -450 L120 -386" fill="none" stroke="#e8e8f0" stroke-width="8" stroke-linejoin="round"/>'
           f'<rect x="-4" y="-540" width="8" height="96" fill="#8a8a9a"/><g id="{fl}"><path d="M4 -540 Q40 -530 70 -540 L70 -500 Q40 -490 4 -500z" fill="#ffd23a"/>'
           f'<path d="M4 -520 Q40 -510 70 -520" stroke="#ff5a5f" stroke-width="10" fill="none"/></g>'
           f'<g transform="translate(-112 -300)"><circle r="26" fill="none" stroke="#ff5a5f" stroke-width="12"/><circle r="26" fill="none" stroke="#fff" stroke-width="12" stroke-dasharray="13.6 13.6"/></g></g>')
    yoyo(k, fl, {"skewY": 8, "scaleX": 0.85, "transformOrigin": "0% 50%"}, 0.3 if k.weather == "windy" else 0.5)
    if k.night:
        put(k, "lights", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-60" y="-378" width="120" height="44" rx="8" fill="{WIN}" opacity="0.6"/>'
                         f'<circle cy="-356" r="110" fill="{WIN}" opacity="0.13"/></g>')
    return svg


def surfboards(x, y, s=1.0):
    out = f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">'
    for dx, rot, c, st in ((-40, -8, "#ff8a3a", "#ffffff"), (30, 6, "#4ac0e8", "#ffd23a"), (90, 14, "#ff6fb0", "#ffffff")):
        out += (f'<g transform="translate({dx} 0) rotate({rot})"><path d="M-28 0 Q-34 -150 0 -230 Q34 -150 28 0z" fill="{c}"/>'
                f'<path d="M0 -226 L0 -4" stroke="{st}" stroke-width="8"/></g>')
    return out + f'<ellipse cx="30" cy="2" rx="110" ry="14" fill="#c89a5a" opacity="0.35"/></g>'


# ============================================================================================ BEACH
@bgkit.theme("beach", weathers=("clear", "cloudy", "windy"), arrangements=2)
def beach(k):
    hz = 560 if k.arr == 0 else 600
    k.sky(horizon=hz + 110)
    sea(k, hz, 900)
    if k.arr == 0:
        put(k, "far", palm_island(330, hz + 6, 0.8))
        far_sail(k, 1060, hz + 46, 0.55)
        sy = 812
        sand(k, sy)
        put(k, "ground", shells(k, 16, sy + 60, 1060))
        put(k, "props", k.tree(150, 930, 1.2, "palm") + k.tree(400, 860, 0.78, "palm"))
        put(k, "props", towel(1640, 900, 0.9) + umbrella(k, 1640, 880, 0.95))
        sc, fl = sandcastle(k, 1790, 1010, 0.8)
        put(k, "props", sc)
        yoyo(k, fl, {"scaleX": 0.7, "transformOrigin": "0% 50%"}, 0.35)
        put(k, "props", beach_ball(k, 1470, 975, 0.9))
        put(k, "props", crab(k, 330, 1030, 0.55, walk=140))
        put(k, "front", bucket(470, 1070, 0.8))
    else:
        put(k, "far", f'<path d="M1500 {hz + 4} Q1600 {hz - 120} 1760 {hz - 150} Q1880 {hz - 160} 1960 {hz - 120} L1960 {hz + 4}z" fill="#7cc07a"/>'
                      f'<path d="M1500 {hz + 4} Q1600 {hz - 100} 1700 {hz - 90} Q1720 {hz - 40} 1760 {hz + 4}z" fill="#a8927a"/>'
                      f'<path d="M1640 {hz - 104} Q1760 {hz - 150} 1900 {hz - 140}" fill="none" stroke="#9ad87a" stroke-width="16" stroke-linecap="round"/>')
        dolphin(k, 980, hz + 70, 0.8, period=4.6)
        far_sail(k, 420, hz + 40, 0.45, col="#ffe2f0", hull="#4a8ad8")
        sy = 832
        sand(k, sy, ("#fff0c4", "#f4d08a"))
        put(k, "ground", shells(k, 14, sy + 60, 1060))
        put(k, "mid", rocks(180, sy + 30, 1.25) + rocks(420, sy + 40, 0.65, weed=False))
        put(k, "mid", splash(k, 120, sy - 70, 1.0, 0.3, 2.6) + splash(k, 430, sy - 20, 0.6, 1.5, 2.6))
        put(k, "props", lifeguard_hut(k, 1690, 920, 1.0))
        put(k, "props", surfboards(1470, 940, 0.8))
        put(k, "props", beach_ball(k, 250, 1000, 0.8, bounce=80, d=0.5))
        put(k, "props", crab(k, 1180, 1040, 0.5, walk=-160, col="#ff7a3a"))
        put(k, "props", towel(170, 1040, 0.8, ("#ff6fb0", "#ffffff")))


# ============================================================================================ HARBOUR
def quay(k, y, cols=("#dccfb8", "#b9a88e")):
    gid = k.id("qy")
    k.defs_add(grad(gid, list(cols)))
    ln = mix(cols[1], "#000000", 0.2)
    out = f'<rect x="-20" y="{y}" width="1960" height="{1100 - y}" fill="url(#{gid})"/>'
    rows = [y + 26]
    h = 30
    while rows[-1] < 1080:
        rows.append(rows[-1] + h)
        h *= 1.28
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        out += f'<rect x="-20" y="{a:.0f}" width="1960" height="3" fill="{ln}" opacity="0.4"/>'
        w = 100 + i * 46
        x = -((i % 2) * w / 2)
        while x < 1940:
            out += f'<rect x="{x:.0f}" y="{a:.0f}" width="3" height="{b - a:.0f}" fill="{ln}" opacity="0.4"/>'
            x += w
    out += f'<rect x="-20" y="{y - 10}" width="1960" height="36" rx="6" fill="#cfc0a6"/><rect x="-20" y="{y - 10}" width="1960" height="8" fill="#ffffff" opacity="0.35"/>'
    out += f'<rect x="-20" y="{y + 22}" width="1960" height="6" fill="#000" opacity="0.08"/>'
    return out


def boardwalk(k, y, col="#c8925a"):
    dk = mix(col, "#000000", 0.25)
    out = f'<rect x="-20" y="{y}" width="1960" height="{1100 - y}" fill="{col}"/>'
    rows = [y]
    h = 22
    while rows[-1] < 1080:
        rows.append(rows[-1] + h)
        h *= 1.18
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        out += f'<rect x="-20" y="{a:.0f}" width="1960" height="{max(2, (b - a) * 0.12):.0f}" fill="{dk}" opacity="0.5"/>'
        if i % 2:
            out += f'<rect x="-20" y="{a:.0f}" width="1960" height="{b - a:.0f}" fill="#fff" opacity="0.06"/>'
        w = 260 + i * 60
        x = k.rnd.uniform(-w, 0)
        while x < 1940:
            out += f'<rect x="{x:.0f}" y="{a:.0f}" width="3" height="{b - a:.0f}" fill="{dk}" opacity="0.45"/>'
            x += w
    out += f'<rect x="-20" y="{y - 14}" width="1960" height="20" rx="4" fill="{mix(col, "#ffffff", 0.15)}"/>'
    return out


def bollard(x, y, s=1.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><ellipse cx="0" cy="0" rx="34" ry="10" fill="#000" opacity="0.15"/>'
            f'<path d="M-24 0 L-20 -50 Q0 -58 20 -50 L24 0z" fill="#3a4a6a"/><ellipse cx="0" cy="-54" rx="32" ry="12" fill="#4a5a7a"/><rect x="-14" y="-40" width="8" height="34" fill="#fff" opacity="0.15"/></g>')


def crate(x, y, s=1.0, col="#d8a060"):
    dk = mix(col, "#000000", 0.25)
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-60" y="-110" width="120" height="110" rx="6" fill="{col}"/>'
            f'<rect x="-60" y="-110" width="120" height="110" rx="6" fill="none" stroke="{dk}" stroke-width="8"/><path d="M-56 -106 L56 -4" stroke="{dk}" stroke-width="8"/>'
            f'<rect x="-60" y="-60" width="120" height="8" fill="{dk}"/></g>')


def barrel(x, y, s=1.0, col="#b8743a"):
    dk = mix(col, "#000000", 0.25)
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-44 0 Q-56 -60 -44 -120 L44 -120 Q56 -60 44 0z" fill="{col}"/>'
            f'<ellipse cx="0" cy="-120" rx="44" ry="12" fill="{mix(col, "#ffffff", 0.2)}"/><path d="M-50 -30 Q0 -20 50 -30 M-52 -90 Q0 -80 52 -90" stroke="#6a6a7a" stroke-width="8" fill="none"/>'
            f'<rect x="-30" y="-110" width="12" height="100" fill="#fff" opacity="0.12"/></g>')


def lobster_pot(x, y, s=1.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-70 0 L-70 -60 Q0 -130 70 -60 L70 0z" fill="#e8d0a0" opacity="0.4"/>'
            f'<path d="M-70 0 L-70 -60 Q0 -130 70 -60 L70 0z M-35 0 Q-40 -80 0 -96 M35 0 Q40 -80 0 -96 M-70 -30 L70 -30" fill="none" stroke="#a8743e" stroke-width="7"/>'
            f'<rect x="-76" y="-6" width="152" height="10" rx="4" fill="#8a5a34"/></g>')


def rope_coil(x, y, s=1.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">' + "".join(f'<ellipse cx="0" cy="{-i * 9}" rx="{56 - i * 4}" ry="{18 - i}" fill="none" stroke="#d8b878" stroke-width="9"/>' for i in range(4))
            + '</g>')


def buoy(k, x, y, s=1.0):
    gid, lt = k.id("by"), k.id("byl")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gid}"><path d="M-40 0 L-26 -80 L26 -80 L40 0z" fill="#ff5a5f"/>'
           f'<rect x="-34" y="-50" width="68" height="18" fill="#fff"/><path d="M-20 -80 L0 -140 L20 -80" fill="none" stroke="#3a4a6a" stroke-width="6"/>'
           f'<circle id="{lt}" cy="-146" r="10" fill="{"#ffe28a" if k.night else "#ffd23a"}"/><ellipse cx="0" cy="0" rx="50" ry="12" fill="#ff5a5f"/></g></g>')
    swing(k, gid, 6, "0 0", 1.6)
    yoyo(k, gid, {"y": -8}, 1.1)
    if k.night:
        yoyo(k, lt, {"opacity": 0.2}, 0.6)
    return svg


def gull(k, x, y, s=1.0):
    hid = k.id("gh")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-6 0 v-16 M6 0 v-16" stroke="#ff9a2a" stroke-width="4"/>'
           f'<path d="M-40 -40 Q-60 -36 -66 -30 L-30 -24z" fill="#8a94a8"/><ellipse cx="0" cy="-36" rx="36" ry="22" fill="#ffffff"/>'
           f'<path d="M-30 -44 Q0 -30 30 -40 Q10 -60 -30 -44z" fill="#a8b2c4"/>'
           f'<g id="{hid}"><circle cx="26" cy="-62" r="16" fill="#ffffff"/><path d="M38 -62 l20 4 l-20 4z" fill="#ffb02a"/><circle cx="30" cy="-66" r="3.5" fill="#222"/></g></g>')

    off = k.rnd.uniform(0, 1)

    def fn(st, t0, t1):
        t = t0 + off
        while t < t1:
            st.tw(f"#{hid}", {"rotation": 26, "svgOrigin": "20 -50", "duration": 0.25, "yoyo": True, "repeat": 1, "ease": "power1.inOut"}, t)
            st.tw(f"#{hid}", {"rotation": -14, "svgOrigin": "20 -50", "duration": 0.3, "yoyo": True, "repeat": 1, "ease": "power1.inOut"}, t + 1.1)
            t += 2.6
    k.anim(fn)
    return svg


def lamp(k, x, y, s=1.0, col="#3a4a6a"):
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-8" y="-300" width="16" height="300" fill="{col}"/>'
           f'<rect x="-28" y="-8" width="56" height="12" rx="6" fill="{col}"/><path d="M-26 -300 L26 -300 L18 -350 L-18 -350z" fill="{mix(col, "#ffffff", 0.15)}"/>'
           f'<rect x="-16" y="-344" width="32" height="40" rx="6" fill="{"#ffe28a" if k.night else "#e8f2ff"}"/><circle cy="-356" r="8" fill="{col}"/></g>')
    if k.night:
        put(k, "lights", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><circle cy="-324" r="90" fill="#ffe28a" opacity="0.22"/>'
                         f'<circle cy="-324" r="30" fill="#ffe28a" opacity="0.5"/><path d="M-20 -304 L-120 0 L120 0 L20 -304z" fill="#ffe28a" opacity="0.1"/></g>')
    return svg


HOUSE_COLS = ("#ff8a8a", "#ffd36a", "#7ac8ff", "#9ee08a", "#c8a0ff", "#ffb07a", "#7ee0d0", "#ff9ac8")


def town_row(k, x0, x1, base, s=1.0, seed_cols=0):
    """row of narrow, colourful harbour houses standing on a far quay at y=base"""
    out = ""
    x = x0
    i = seed_cols
    while x < x1:
        w = k.rnd.uniform(90, 130) * s
        h = k.rnd.uniform(140, 230) * s
        c = HOUSE_COLS[i % len(HOUSE_COLS)]
        roof = mix(c, "#4a2a4a", 0.45)
        kind = i % 3
        if kind == 0:
            top = f'<path d="M{x - 6:.0f} {base - h:.0f} L{x + w / 2:.0f} {base - h - w * 0.55:.0f} L{x + w + 6:.0f} {base - h:.0f}z" fill="{roof}"/>'
        elif kind == 1:
            top = f'<path d="M{x:.0f} {base - h:.0f} v-14 h{w * 0.2:.0f} v-14 h{w * 0.2:.0f} v-14 h{w * 0.2:.0f} v14 h{w * 0.2:.0f} v14 h{w * 0.2:.0f} v14z" fill="{c}"/><rect x="{x - 4:.0f}" y="{base - h - 4:.0f}" width="{w + 8:.0f}" height="10" fill="{roof}"/>'
        else:
            top = f'<path d="M{x - 4:.0f} {base - h:.0f} Q{x + w / 2:.0f} {base - h - w * 0.45:.0f} {x + w + 4:.0f} {base - h:.0f}z" fill="{roof}"/>'
        out += f'<rect x="{x:.0f}" y="{base - h:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{c}"/>{top}<rect x="{x + w * 0.72:.0f}" y="{base - h:.0f}" width="{w * 0.28:.0f}" height="{h:.0f}" fill="#000" opacity="0.07"/>'
        for wy in range(int(base - h + 18 * s), int(base - 40 * s), int(46 * s)):
            for wx in (x + w * 0.18, x + w * 0.58):
                lit = k.night and k.rnd.random() < 0.7
                out += f'<rect x="{wx:.0f}" y="{wy}" width="{w * 0.24:.0f}" height="{26 * s:.0f}" rx="4" fill="{"#ffffff" if not k.night else "#3a3a6a"}" opacity="0.85"/>'
                if lit:
                    put(k, "lights", f'<rect x="{wx:.0f}" y="{wy}" width="{w * 0.24:.0f}" height="{26 * s:.0f}" rx="4" fill="{WIN}" opacity="{0.6 + 0.3 * k.rnd.random():.2f}"/>')
        out += f'<rect x="{x + w * 0.38:.0f}" y="{base - 36 * s:.0f}" width="{w * 0.24:.0f}" height="{36 * s:.0f}" rx="{w * 0.1:.0f}" fill="{roof}"/>'
        x += w + k.rnd.uniform(0, 8)
        i += 1
    return out


def tugboat(k, x, y, s=1.0, d=40.0, dx=900):
    gid, bid = k.id("tg"), k.id("tgb")
    smoke = "".join(f'<circle id="{gid}s{i}" cx="30" cy="-150" r="{12 + i * 4}" fill="#ffffff" opacity="0.8"/>' for i in range(3))
    win = WIN if k.night else "#bfe6ff"
    put(k, "far", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gid}"><g id="{bid}">{smoke}'
                  f'<rect x="18" y="-150" width="26" height="60" fill="#ff5a5f"/><rect x="18" y="-150" width="26" height="12" fill="#2a2a3a"/>'
                  f'<rect x="-60" y="-110" width="110" height="64" rx="8" fill="#fff4e0"/><rect x="-46" y="-98" width="34" height="26" rx="5" fill="{win}"/><rect x="0" y="-98" width="34" height="26" rx="5" fill="{win}"/>'
                  f'<path d="M-130 -50 L150 -50 Q140 0 100 10 L-100 10 Q-130 0 -130 -50z" fill="#3a6ac8"/><path d="M-128 -38 L148 -38" stroke="#ffd23a" stroke-width="8"/>'
                  f'<path d="M-130 -50 Q-150 -40 -136 -20" fill="none" stroke="#2a2a3a" stroke-width="10"/></g></g></g>')
    cross(k, gid, dx / s, d, k.rnd.random())
    swing(k, bid, 3, "0 0", 1.5)

    def sm(st, t0, t1):
        for i in range(3):
            st.tw(f"#{gid}s{i}", {"y": -90, "x": -50, "scale": 1.8, "opacity": 0, "transformOrigin": "50% 50%", "duration": 2.0, "repeat": rep(t0, t1, 2.0), "ease": "none"}, t0 - i * 0.66)
    k.anim(sm)


@bgkit.theme("harbour", weathers=("clear", "cloudy", "windy", "rain"), arrangements=2)
def harbour(k):
    if k.arr == 0:
        hz = 560
        k.sky(horizon=hz + 110)
        # far headland with a village on the left, breakwater with a little lighthouse on the right
        put(k, "far", f'<path d="M-20 {hz + 2} L-20 {hz - 150} Q160 {hz - 210} 360 {hz - 150} Q520 {hz - 90} 640 {hz + 2}z" fill="#9ccf7e"/>'
                      f'<path d="M-20 {hz + 2} L-20 {hz - 90} Q220 {hz - 140} 420 {hz - 70} Q520 {hz - 30} 560 {hz + 2}z" fill="#88c06c"/>')
        put(k, "far", town_row(k, 40, 460, hz - 60, 0.45, 2))
        sea(k, hz, 900)
        put(k, "far", f'<rect x="1260" y="{hz + 30}" width="700" height="26" rx="8" fill="#b8b0a8"/><rect x="1260" y="{hz + 30}" width="700" height="8" rx="4" fill="#d8d0c8"/>')
        put(k, "far", lighthouse(k, 1330, hz + 34, 0.3))
        put(k, "mid", fishing_boat(k, 330, 838, 0.95))
        put(k, "mid", rowboat(k, 960, 812, 0.6, col="#ffd23a", inner="#d89a5a", oars=False))
        put(k, "mid", buoy(k, 1240, 740, 0.6))
        put(k, "mid", sailboat(k, 1660, 846, 0.95, hull="#3a8ae8", sail=("#ffffff", "#ffb0c0"), flag="#ff5a5f"))
        rain_ripples(k, hz + 40, 820, 12)
        put(k, "ground", quay(k, 840))
        # mooring ropes from bollards to the boats
        put(k, "ground", f'<path d="M150 836 Q240 830 300 800" fill="none" stroke="#d8b878" stroke-width="5"/><path d="M1770 836 Q1720 830 1700 806" fill="none" stroke="#d8b878" stroke-width="5"/>')
        put(k, "props", bollard(150, 860, 0.9) + bollard(1770, 860, 0.9) + gull(k, 150, 806, 0.7))
        put(k, "props", crate(110, 1000, 0.9) + crate(220, 990, 0.7, "#e8b878") + barrel(300, 1030, 0.85) + rope_coil(440, 1010, 0.8))
        put(k, "props", lobster_pot(1560, 1000, 0.9) + barrel(1680, 1020, 0.8, "#4a8ad8") + lamp(k, 1840, 1010, 1.05))
    else:
        hz = 600
        k.sky(horizon=hz + 110)
        sea(k, hz, 900, rows=4)
        put(k, "far", f'<rect x="-20" y="{hz - 40}" width="1960" height="50" fill="#c8bca8"/><rect x="-20" y="{hz - 40}" width="1960" height="8" fill="#e0d6c4"/>')
        put(k, "far", town_row(k, -20, 1960, hz - 38, 0.78, 0))
        put(k, "far", f'<rect x="-20" y="{hz + 4}" width="1960" height="10" fill="#8a7a6a" opacity="0.5"/>')
        tugboat(k, -200, hz + 76, 0.5, d=50, dx=2400)
        put(k, "mid", fishing_boat(k, 1620, 846, 1.1, hull="#ff5a5f", cabin="#ffffff", trim="#3a6ac8"))
        put(k, "mid", rowboat(k, 1180, 818, 0.55, col="#7ac8a0", inner="#c8865a", oars=False))
        put(k, "mid", buoy(k, 760, 760, 0.55))
        rain_ripples(k, hz + 40, 830, 12)
        put(k, "ground", boardwalk(k, 846))
        # fish stall with striped awning on the left
        aw = k.id("aw")
        stall = (f'<g transform="translate(250 960)"><rect x="-190" y="-230" width="14" height="230" fill="#8a5a34"/><rect x="176" y="-230" width="14" height="230" fill="#8a5a34"/>'
                 f'<rect x="-200" y="-90" width="400" height="90" rx="8" fill="#a8743e"/><rect x="-200" y="-90" width="400" height="16" fill="#c8925a"/>'
                 + "".join(f'<g transform="translate({fx} -100)"><ellipse rx="30" ry="14" fill="{fc}"/><path d="M-28 0 L-46 -12 L-46 12z" fill="{fc}"/><circle cx="16" cy="-3" r="3" fill="#222"/></g>'
                           for fx, fc in ((-120, "#8ac8ff"), (-40, "#ffb07a"), (40, "#c8d8e8"), (120, "#ff9ac8")))
                 + f'<g id="{aw}"><path d="M-220 -230 L220 -230 L200 -300 L-200 -300z" fill="#fff"/>'
                 + "".join(f'<path d="M{-200 + j * 50} -300 L{-220 + j * 55} -230 L{-165 + j * 55} -230 L{-150 + j * 50} -300z" fill="#3a8ae8"/>' for j in range(0, 8, 2))
                 + ''.join(f'<path d="M{-220 + j * 55} -230 q27 30 55 0" fill="{"#3a8ae8" if j % 2 == 0 else "#ffffff"}"/>' for j in range(8)) + '</g></g>')
        put(k, "props", stall)
        yoyo(k, aw, {"skewX": 3, "transformOrigin": "50% 100%"}, 0.9 if k.weather == "windy" else 1.6)
        if k.night:
            put(k, "lights", '<g transform="translate(250 960)"><circle cy="-150" r="170" fill="#ffd86a" opacity="0.12"/></g>')
        put(k, "props", bollard(1420, 866, 0.8) + bollard(1880, 866, 0.8) + gull(k, 1880, 816, 0.7))
        put(k, "ground", '<path d="M1420 840 Q1440 836 1470 812" fill="none" stroke="#d8b878" stroke-width="5"/>')
        put(k, "props", crate(1560, 1040, 0.85, "#e8b878") + crate(1640, 1020, 0.7) + lobster_pot(1790, 1040, 0.85) + lamp(k, 470, 1010, 1.0))
        put(k, "front", rope_coil(110, 1070, 0.9))


# ============================================================================================ LIGHTHOUSE COAST
def bench(x, y, s=1.0, col="#c8865a"):
    dk = mix(col, "#000000", 0.25)
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-110" y="-60" width="10" height="60" fill="{dk}"/><rect x="100" y="-60" width="10" height="60" fill="{dk}"/>'
            f'<rect x="-120" y="-70" width="240" height="16" rx="5" fill="{col}"/><rect x="-120" y="-130" width="240" height="14" rx="5" fill="{col}"/>'
            f'<rect x="-120" y="-104" width="240" height="14" rx="5" fill="{col}"/><rect x="-110" y="-130" width="10" height="70" fill="{dk}"/><rect x="100" y="-130" width="10" height="70" fill="{dk}"/></g>')


def cottage_small(k, x, y, s=1.0, wall="#ffffff", roof="#3a6ac8"):
    win = WIN if k.night else "#bfe6ff"
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-130" y="-150" width="260" height="150" fill="{wall}"/>'
           f'<path d="M-150 -146 L0 -250 L150 -146z" fill="{roof}"/><rect x="60" y="-240" width="30" height="60" fill="{mix(roof, "#000000", 0.2)}"/>'
           f'<rect x="-100" y="-110" width="56" height="50" rx="6" fill="{win}" stroke="#fff" stroke-width="5"/><rect x="40" y="-110" width="56" height="50" rx="6" fill="{win}" stroke="#fff" stroke-width="5"/>'
           f'<rect x="-22" y="-90" width="44" height="90" rx="20" fill="#e8574f"/><rect x="90" y="-150" width="40" height="150" fill="#000" opacity="0.06"/></g>')
    if k.night:
        put(k, "lights", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-100" y="-110" width="56" height="50" rx="6" fill="{WIN}" opacity="0.7"/>'
                         f'<rect x="40" y="-110" width="56" height="50" rx="6" fill="{WIN}" opacity="0.7"/><circle cx="0" cy="-85" r="150" fill="{WIN}" opacity="0.1"/></g>')
    return svg


def signpost(k, x, y, s=1.0):
    gid = k.id("sg")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-7" y="-200" width="14" height="200" fill="#8a5a34"/>'
           f'<g id="{gid}"><path d="M0 -190 L110 -190 L134 -170 L110 -150 L0 -150z" fill="#e8b878"/></g>'
           f'<path d="M0 -136 L-100 -136 L-124 -116 L-100 -96 L0 -96z" fill="#d8a060"/>'
           f'<path d="M20 -170 h70 M-20 -116 h-70" stroke="#a8743e" stroke-width="6" stroke-linecap="round"/></g>')
    swing(k, gid, 2.5, "0 -170", 1.3)
    return svg


def beach_grass(k, x, y, s=1.0, col="#7ab84a", n=7):
    gid = k.id("bg")
    blades = "".join(f'<path d="M{(i - n / 2) * 10:.0f} 0 Q{(i - n / 2) * 18:.0f} {-60 - 30 * (i % 3)} {(i - n / 2) * 30:.0f} {-100 - 40 * (i % 3)}" fill="none" stroke="{col if i % 2 else mix(col, "#ffffff", 0.2)}" stroke-width="7" stroke-linecap="round"/>' for i in range(n))
    svg = f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gid}">{blades}</g></g>'
    swing(k, gid, 4 if k.weather != "windy" else 9, "0 0", 1.6 + k.rnd.uniform(0, 0.6))
    return svg


@bgkit.theme("lighthouse_coast", weathers=("clear", "cloudy", "windy", "rain"), arrangements=2)
def lighthouse_coast(k):
    if k.arr == 0:
        hz = 590
        k.sky(horizon=hz + 110)
        sea(k, hz, 900)
        far_sail(k, 780, hz + 50, 0.5)
        put(k, "mid", rocks(300, 820, 0.9, ("#8a8aa0", "#6e6e86", "#a8a8bc"), weed=False) + rocks(520, 806, 0.45, ("#8a8aa0", "#6e6e86", "#a8a8bc"), weed=False))
        put(k, "mid", splash(k, 250, 740, 1.0, 0.2, 2.8) + splash(k, 520, 760, 0.55, 1.6, 2.8))
        rain_ripples(k, hz + 30, 800, 10)
        # grassy headland: grass ground with a cliff face dropping to the sea on the right
        k.ground(840, ("#9ed86a", "#62b442"), flowers=True)
        hg = k.id("hd")
        k.defs_add(f'<linearGradient id="{hg}" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="780" y2="1080"><stop offset="0" stop-color="#9ed86a"/><stop offset="1" stop-color="#62b442"/></linearGradient>')
        put(k, "ground", f'<path d="M1400 1090 Q1420 900 1480 850 Q1560 790 1660 782 Q1800 774 1960 790 L1960 1090z" fill="url(#{hg})"/>'
                         f'<path d="M1470 858 Q1560 796 1660 790 Q1800 782 1960 798" fill="none" stroke="#b6e488" stroke-width="10" stroke-linecap="round"/>')
        put(k, "mid", lighthouse(k, 1680, 800, 1.05))
        put(k, "mid", cottage_small(k, 1460, 820, 0.62))
        put(k, "props", k.bush(1520, 900, 0.6, berries="#ff6a8a") + k.bush(1860, 920, 0.7))
        put(k, "props", bench(280, 990, 0.9) + signpost(k, 450, 1000, 0.85))
        put(k, "props", beach_grass(k, 70, 1080, 1.2) + beach_grass(k, 1880, 1090, 1.1, "#6aa84a"))
    else:
        hz = 620
        k.sky(horizon=hz + 110)
        sea(k, hz, 900)
        # rocky islet with the lighthouse on the left, waves crashing round it
        put(k, "mid", f'<g transform="translate(-180 0)"><path d="M140 {hz + 150} Q170 {hz + 40} 280 {hz + 20} Q400 {hz + 10} 450 {hz + 60} Q520 {hz + 110} 520 {hz + 150}z" fill="#7e7a96"/>'
                      f'<path d="M300 {hz + 150} Q330 {hz + 40} 420 {hz + 44} Q500 {hz + 80} 520 {hz + 150}z" fill="#686480"/>'
                      f'<path d="M180 {hz + 70} Q240 {hz + 30} 300 {hz + 30}" fill="none" stroke="#9a96b0" stroke-width="12" stroke-linecap="round"/></g>')
        put(k, "mid", lighthouse(k, 130, hz + 30, 0.45))
        put(k, "mid", splash(k, -20, hz + 120, 0.9, 0.3, 2.6) + splash(k, 330, hz + 120, 0.8, 1.6, 2.6))
        far_sail(k, 1100, hz + 40, 0.45, col="#ffffff", hull="#3a8ae8")
        rain_ripples(k, hz + 30, 820, 10)
        sy = 838
        sand(k, sy, ("#f8e2b0", "#e6c488"))
        put(k, "ground", shells(k, 12, sy + 60, 1060))
        # dune with beach grass on the right, rowboat pulled up on the sand
        put(k, "ground", f'<path d="M1440 1090 Q1480 900 1640 860 Q1800 830 1960 850 L1960 1090z" fill="#f0d49c"/>'
                         f'<path d="M1480 960 Q1560 880 1700 862" fill="none" stroke="#fff0c8" stroke-width="10" stroke-linecap="round" opacity="0.8"/>')
        put(k, "props", beach_grass(k, 1560, 900, 0.9) + beach_grass(k, 1700, 880, 1.1) + beach_grass(k, 1860, 890, 1.0) + beach_grass(k, 1480, 960, 0.7))
        put(k, "props", f'<g transform="translate(1650 1020) rotate(-6)">{rowboat(k, 0, 0, 0.9, col="#3a8ae8", inner="#c8865a", oars=False, float_=False)}</g>')
        put(k, "props", lobster_pot(1840, 1060, 0.8) + rope_coil(1480, 1060, 0.7))
        put(k, "props", crab(k, 330, 1010, 0.5, walk=150))
        put(k, "props", rocks(120, 1000, 0.7, ("#9a8aa8", "#7e6e92", "#b4a6c2")))
        put(k, "front", beach_grass(k, 40, 1100, 1.3, "#6aa84a"))


# ============================================================================================ ISLAND
def tiki_hut(k, x, y, s=1.0):
    fr = k.id("tk")
    win = WIN if k.night else "#7a4a2a"
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><ellipse cx="0" cy="4" rx="200" ry="24" fill="#c89a5a" opacity="0.35"/>'
           f'<rect x="-150" y="-250" width="300" height="250" fill="#e8c07a"/>'
           + "".join(f'<rect x="{xx}" y="-250" width="12" height="250" fill="#c8964a" opacity="0.6"/>' for xx in range(-146, 150, 30))
           + f'<rect x="-40" y="-150" width="80" height="150" rx="10" fill="#7a4a2a"/>'
           f'<rect x="70" y="-180" width="56" height="56" rx="8" fill="{win}"/><rect x="-126" y="-180" width="56" height="56" rx="8" fill="{win}"/>'
           f'<g id="{fr}"><path d="M-220 -230 L0 -420 L220 -230z" fill="#e0b860"/><path d="M-220 -230 L0 -420 L-60 -230z" fill="#f0cc78"/>'
           + "".join(f'<path d="M{xx} -232 l14 40 l14 -40z" fill="#d0a84e"/>' for xx in range(-220, 220, 28))
           + '</g></g>')
    yoyo(k, fr, {"skewX": 1.5, "transformOrigin": "50% 100%"}, 1.2 if k.weather == "windy" else 2.2)
    if k.night:
        put(k, "lights", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="70" y="-180" width="56" height="56" rx="8" fill="{WIN}" opacity="0.7"/>'
                         f'<rect x="-126" y="-180" width="56" height="56" rx="8" fill="{WIN}" opacity="0.7"/><circle cy="-150" r="200" fill="{WIN}" opacity="0.1"/></g>')
    return svg


def torch(k, x, y, s=1.0):
    fid = k.id("tch")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-6" y="-170" width="12" height="170" fill="#8a5a34"/>'
           f'<path d="M-16 -170 L16 -170 L10 -150 L-10 -150z" fill="#6a4a2a"/></g>')
    flame = (f'<g transform="translate({x:.0f} {y - 172 * s:.0f}) scale({s:.2f})"><g id="{fid}"><path d="M0 -60 Q20 -30 14 -8 Q8 6 0 6 Q-8 6 -14 -8 Q-20 -30 0 -60z" fill="#ff8a2a"/>'
             f'<path d="M0 -36 Q10 -18 7 -4 Q4 4 0 4 Q-4 4 -7 -4 Q-10 -18 0 -36z" fill="#ffe27a"/></g>'
             + (f'<circle cy="-20" r="70" fill="#ffb84a" opacity="0.2"/>' if k.night else "") + '</g>')
    put(k, "lights" if k.night or k.time == "sunset" else "props", flame)
    yoyo(k, fid, {"scaleY": 1.25, "scaleX": 0.85, "transformOrigin": "50% 100%"}, 0.18)
    return svg


def chest(k, x, y, s=1.0):
    lid = k.id("ch")
    sp = k.id("chs")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><ellipse cx="0" cy="0" rx="90" ry="16" fill="#c89a5a" opacity="0.4"/>'
           f'<circle cx="-20" cy="-74" r="10" fill="#ffd23a"/><circle cx="6" cy="-78" r="10" fill="#ffe27a"/><circle cx="28" cy="-74" r="10" fill="#ffd23a"/>'
           f'<rect x="-70" y="-70" width="140" height="70" rx="6" fill="#a8642a"/><rect x="-70" y="-70" width="140" height="70" rx="6" fill="none" stroke="#ffc83a" stroke-width="6"/>'
           f'<path d="M-40 -70 v70 M40 -70 v70" stroke="#ffc83a" stroke-width="6"/>'
           f'<g id="{lid}"><path d="M-72 -70 Q-72 -120 0 -120 Q72 -120 72 -70z" fill="#b8743a"/><path d="M-72 -70 Q-72 -120 0 -120 Q72 -120 72 -70" fill="none" stroke="#ffc83a" stroke-width="6"/></g>'
           f'<rect x="-10" y="-60" width="20" height="24" rx="4" fill="#ffc83a"/>'
           f'<g id="{sp}">{sparkle(-50, -110, 14, "#fff6c0")}{sparkle(56, -100, 10, "#fff6c0")}</g>'
           f'<path d="M-90 0 Q-60 -26 -10 -14 Q40 -28 90 0z" fill="#f2c97e"/></g>')
    if k.night:
        put(k, "lights", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><circle cy="-80" r="110" fill="#ffd86a" opacity="0.16"/>'
                         f'<circle cx="-20" cy="-74" r="10" fill="#ffd23a"/><circle cx="6" cy="-78" r="10" fill="#ffe27a"/><circle cx="28" cy="-74" r="10" fill="#ffd23a"/></g>')

    def fn(st, t0, t1):
        t = t0 + 0.4
        while t < t1:
            st.tw(f"#{lid}", {"rotation": -28, "svgOrigin": "-70 -72", "duration": 0.5, "ease": "back.out"}, t)
            st.tw(f"#{lid}", {"rotation": 0, "svgOrigin": "-70 -72", "duration": 0.4, "ease": "power2.in"}, t + 1.6)
            t += 3.6
        st.tw(f"#{sp}", {"opacity": 0.1, "duration": 0.5, "yoyo": True, "repeat": rep(t0, t1, 0.5), "ease": "sine.inOut"}, t0)
    k.anim(fn)
    return svg


def bottle(k, x, y, s=1.0):
    gid = k.id("bt")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gid}"><g transform="rotate(-24)"><rect x="-40" y="-20" width="70" height="40" rx="16" fill="#8ad8b8" opacity="0.85"/>'
           f'<rect x="28" y="-10" width="26" height="20" rx="6" fill="#8ad8b8" opacity="0.85"/><rect x="52" y="-11" width="12" height="22" rx="3" fill="#c8864a"/>'
           f'<rect x="-28" y="-12" width="44" height="24" rx="5" fill="#fff4d8"/><rect x="-30" y="-16" width="60" height="8" rx="4" fill="#fff" opacity="0.5"/></g></g></g>')
    swing(k, gid, 10, "0 0", 1.4)
    yoyo(k, gid, {"y": -10}, 1.0)
    return svg


def volcano(k, x, y, s=1.0):
    ids = [k.id("vs") for _ in range(4)]
    out = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">'
           + "".join(f'<circle id="{i}" cx="0" cy="-170" r="{24 + j * 8}" fill="#eef0f6" opacity="0"/>' for j, i in enumerate(ids))
           + f'<path d="M-260 4 Q-140 -60 -60 -150 L60 -150 Q140 -60 260 4z" fill="#8a9ab8"/>'
           f'<path d="M0 4 L40 -150 L60 -150 Q140 -60 260 4z" fill="#7a88a8"/><path d="M-60 -150 Q-50 -100 -20 -110 Q0 -90 20 -116 Q50 -96 60 -150z" fill="#ff8a3a"/>'
           f'<path d="M-260 4 Q-160 -40 -80 -40 Q-20 -30 20 -50 Q120 -50 260 4z" fill="#6ab45a"/></g>')

    def fn(st, t0, t1):
        for j, i in enumerate(ids):
            st.tw(f"#{i}", {"x": 0, "y": 0, "scale": 0.5, "opacity": 0.9, "transformOrigin": "50% 50%"}, t0, "set")
            st.tw(f"#{i}", {"x": 90, "y": -170, "scale": 1.8, "opacity": 0, "duration": 3.2, "repeat": rep(t0, t1, 3.2), "ease": "sine.out"}, t0 - j * 0.8)
    k.anim(fn)
    return out


def whale(k, x, y, s=1.0):
    sp = k.id("wsp")
    gid = k.id("wh")
    out = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gid}"><path d="M-160 10 Q-120 -60 0 -64 Q110 -64 150 0z" fill="#4a6ab8"/>'
           f'<path d="M-120 -10 Q-40 -50 40 -40" fill="none" stroke="#7a9ad8" stroke-width="10" stroke-linecap="round"/><circle cx="90" cy="-24" r="7" fill="#1a1a3a"/>'
           f'<path d="M-160 10 Q-200 -40 -230 -60 Q-210 -20 -250 -10 Q-200 0 -160 10z" fill="#3a5aa8"/></g>'
           f'<g id="{sp}" opacity="0"><path d="M30 -64 Q20 -130 -30 -150 M30 -64 Q30 -140 30 -170 M30 -64 Q40 -130 90 -150" fill="none" stroke="#e8f6ff" stroke-width="10" stroke-linecap="round"/>'
           f'<circle cx="-34" cy="-154" r="12" fill="#e8f6ff"/><circle cx="30" cy="-176" r="12" fill="#e8f6ff"/><circle cx="94" cy="-154" r="12" fill="#e8f6ff"/></g>'
           f'<path d="M-200 10 Q0 -6 200 10" stroke="#ffffff" stroke-width="6" fill="none" opacity="0.7"/></g>')

    def fn(st, t0, t1):
        t = t0 + 0.5
        while t < t1:
            st.tw(f"#{sp}", {"opacity": 1, "scale": 0.3, "transformOrigin": "50% 100%"}, t, "set")
            st.tw(f"#{sp}", {"scale": 1, "duration": 0.6, "ease": "power2.out"}, t)
            st.tw(f"#{sp}", {"opacity": 0, "duration": 0.6, "ease": "power1.in"}, t + 0.9)
            t += 3.4
        st.tw(f"#{gid}", {"y": 8, "duration": 1.7, "yoyo": True, "repeat": rep(t0, t1, 1.7), "ease": "sine.inOut"}, t0)
    k.anim(fn)
    return out


def raft(k, x, y, s=1.0):
    sl = k.id("rs")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">'
           f'<rect x="-6" y="-300" width="12" height="290" fill="#8a5a34"/>'
           f'<g id="{sl}"><path d="M6 -290 Q120 -200 110 -80 L6 -80z" fill="#fff4e0"/><path d="M6 -250 Q60 -200 80 -150" fill="none" stroke="#ff5a5f" stroke-width="10"/></g>'
           + "".join(f'<rect x="{xx}" y="-34" width="38" height="44" rx="14" fill="{"#c8925a" if i % 2 else "#b07a44"}"/>' for i, xx in enumerate(range(-170, 170, 38)))
           + f'<path d="M-170 -14 L170 -14" stroke="#e8d090" stroke-width="5"/></g>')
    yoyo(k, sl, {"scaleX": 0.85, "transformOrigin": "0% 50%"}, 0.6 if k.weather == "windy" else 1.1)
    return svg


@bgkit.theme("island", weathers=("clear", "cloudy", "windy"), arrangements=2)
def island(k):
    hz = 580
    k.sky(horizon=hz + 110)
    sea(k, hz, 1080, rows=6, rdepth=830)
    if k.arr == 0:
        put(k, "far", volcano(k, 430, hz + 4, 0.6))
        put(k, "far", palm_island(1560, hz + 6, 0.55) if k.time != "sunset" else palm_island(1160, hz + 6, 0.5))
        far_sail(k, 900, hz + 44, 0.45)
    else:
        put(k, "far", palm_island(1500, hz + 6, 0.7) + palm_island(1250, hz + 4, 0.35))
        put(k, "far", whale(k, 430, hz + 90, 0.6))
    # the island: turquoise shallows, foam ring, sand
    top = 822 if k.arr == 0 else 836
    path = f"M-60 1100 L-60 990 Q60 {top + 60} 400 {top + 10} Q960 {top - 24} 1520 {top + 10} Q1860 {top + 60} 1980 990 L1980 1100z"
    lid, fid = k.id("lg"), k.id("fo")
    put(k, "mid", f'<g transform="translate(960 990) scale(1.07 1.1) translate(-960 -990)"><g id="{lid}"><path d="{path}" fill="#8ff0e6" opacity="0.75"/></g></g>'
                  f'<g transform="translate(960 990) scale(1.025 1.03) translate(-960 -990)"><g id="{fid}"><path d="{path}" fill="#ffffff" opacity="0.9"/></g></g>')
    yoyo(k, lid, {"scale": 1.02, "transformOrigin": "50% 100%"}, 2.0)
    yoyo(k, fid, {"scale": 1.012, "opacity": 0.6, "transformOrigin": "50% 100%"}, 1.6)
    gid = k.id("isd")
    k.defs_add(grad(gid, ["#fff0c0", "#f2cc84"]))
    dots = "".join(f'<circle cx="{k.rnd.uniform(60, 1860):.0f}" cy="{k.rnd.uniform(top + 50, 1075):.0f}" r="{k.rnd.uniform(1.5, 3.5):.1f}" fill="#d0a060" opacity="0.5"/>' for _ in range(110))
    put(k, "ground", f'<path d="{path}" fill="url(#{gid})"/>{dots}')
    put(k, "ground", shells(k, 12, top + 70, 1050))
    if k.arr == 0:
        put(k, "mid", k.tree(1860, 880, 0.85, "palm"))
        put(k, "props", k.tree(170, 960, 1.25, "palm"))
        put(k, "props", tiki_hut(k, 1670, 930, 0.95) + torch(k, 1460, 960, 0.9))
        put(k, "props", chest(k, 1470, 1040, 0.7))
        put(k, "props", crab(k, 420, 1040, 0.5, walk=120, col="#ff6a3a"))
        put(k, "front", bottle(k, 1880, 1050, 0.8))
    else:
        put(k, "props", raft(k, 230, 990, 0.9))
        put(k, "props", k.tree(1700, 960, 1.3, "palm") + k.tree(1880, 900, 0.8, "palm"))
        put(k, "props", '<g transform="translate(1480 1010)"><path d="M-50 -30 L50 30 M50 -30 L-50 30" stroke="#e8463e" stroke-width="16" stroke-linecap="round"/>'
                        '<g transform="translate(80 -10) rotate(14)"><rect x="-6" y="-170" width="12" height="130" rx="5" fill="#8a5a34"/><path d="M-26 -50 L26 -50 L20 10 Q0 22 -20 10z" fill="#9aa4b8"/></g></g>')
        put(k, "props", '<g transform="translate(1590 1050)"><circle cx="-30" r="22" fill="#7a4a22"/><circle cx="20" cy="4" r="20" fill="#6a3a1a"/><circle cx="-36" cy="-6" r="6" fill="#3a2010"/></g>')
        put(k, "props", crab(k, 460, 1050, 0.48, walk=-120, col="#ff4a6a"))
        put(k, "front", bottle(k, 60, 1040, 0.7))


# ============================================================================================ ARCTIC
ICE_SEA = {"morning": ("#7ab8e0", "#3a8ac8", "#2a6aae"), "day": ("#5ab0e8", "#2a86cc", "#1a62aa"),
           "sunset": ("#d0a0c0", "#7a80c8", "#3a5aa8"), "night": ("#2e4a88", "#1e3a74", "#142c60")}


def ice_ground(k, y, wave=18):
    gid = k.id("ice")
    k.defs_add(grad(gid, ["#ffffff", "#e6f2fc", "#c8def2"]))
    top = f"M-30 1100 L-30 {y + 6} Q300 {y - wave} 700 {y + 4} Q1200 {y + wave} 1500 {y - 6} Q1760 {y - wave} 1960 {y + 2} L1960 1100z"
    out = f'<path d="{top}" transform="translate(0 26)" fill="#8ec2e6"/><path d="{top}" transform="translate(0 14)" fill="#b4daf2"/><path d="{top}" fill="url(#{gid})"/>'
    for _ in range(9):
        x, yy = k.rnd.uniform(0, 1920), k.rnd.uniform(y + 60, 1060)
        out += f'<ellipse cx="{x:.0f}" cy="{yy:.0f}" rx="{k.rnd.uniform(80, 200):.0f}" ry="{k.rnd.uniform(8, 18):.0f}" fill="#b8d6ee" opacity="0.5"/>'
    for _ in range(6):
        x, yy = k.rnd.uniform(0, 1920), k.rnd.uniform(y + 40, 1060)
        if 520 < x < 1400:
            continue
        out += (f'<path d="M{x:.0f} {yy:.0f} l{k.rnd.uniform(20, 50):.0f} {k.rnd.uniform(4, 12):.0f} l{k.rnd.uniform(10, 30):.0f} {k.rnd.uniform(-14, -4):.0f} '
                f'l{k.rnd.uniform(20, 40):.0f} {k.rnd.uniform(2, 10):.0f}" fill="none" stroke="#a8cce8" stroke-width="3" stroke-linecap="round"/>')
    put(k, "ground", out)
    ids = []
    sp = ""
    for i in range(12):
        sid = k.id("isp")
        ids.append(sid)
        sp += sparkle(k.rnd.uniform(20, 1900), k.rnd.uniform(y + 30, 1070), k.rnd.uniform(6, 11), "#ffffff", sid)
    put(k, "lights" if k.night else "ground", f'<g opacity="{0.6 if k.night else 1}">{sp}</g>')
    twinkle(k, ids, 0.0, 0.5)


def penguin(k, x, y, s=1.0, baby=False, flap=True, waddle=True, face=1):
    gid, fl, fr = k.id("pg"), k.id("pgl"), k.id("pgr")
    body, belly = ("#2c3452", "#ffffff") if not baby else ("#9aa4b8", "#eef2f8")
    head = "#2c3452" if not baby else "#5a6478"
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s * face:.2f} {s:.2f})"><ellipse cx="0" cy="0" rx="44" ry="10" fill="#6a9ac8" opacity="0.3"/><g id="{gid}">'
           f'<ellipse cx="-16" cy="-4" rx="16" ry="8" fill="#ff9a2a"/><ellipse cx="16" cy="-4" rx="16" ry="8" fill="#ff9a2a"/>'
           f'<g id="{fl}"><path d="M-36 -110 Q-66 -70 -56 -40 Q-46 -60 -34 -76z" fill="{body}"/></g>'
           f'<g id="{fr}"><path d="M36 -110 Q66 -70 56 -40 Q46 -60 34 -76z" fill="{body}"/></g>'
           f'<ellipse cx="0" cy="-74" rx="42" ry="72" fill="{body}"/><ellipse cx="0" cy="-60" rx="30" ry="54" fill="{belly}"/>'
           f'<path d="M-30 -118 Q-30 -150 0 -150 Q30 -150 30 -118 Q30 -96 0 -96 Q-30 -96 -30 -118z" fill="{head}"/>'
           f'<path d="M-24 -112 Q-12 -130 0 -112 Q12 -130 24 -112 Q24 -94 0 -92 Q-24 -94 -24 -112z" fill="{belly}"/>'
           f'<circle cx="-11" cy="-116" r="6" fill="#1a1a2a"/><circle cx="11" cy="-116" r="6" fill="#1a1a2a"/><circle cx="-9" cy="-118" r="2" fill="#fff"/><circle cx="13" cy="-118" r="2" fill="#fff"/>'
           f'<path d="M-9 -106 L9 -106 L0 -94z" fill="#ff9a2a"/><ellipse cx="-20" cy="-102" rx="6" ry="4" fill="#ff8aa8" opacity="0.6"/><ellipse cx="20" cy="-102" rx="6" ry="4" fill="#ff8aa8" opacity="0.6"/>'
           + ('<path d="M-6 -150 Q0 -166 6 -150" fill="#5a6478"/>' if baby else "") + '</g></g>')
    off = k.rnd.uniform(0, 0.5)
    if waddle:
        swing(k, gid, 6, "0 0", 0.42 + off * 0.2, off * 0.3)
    if flap:
        def fn(st, t0, t1, off=off):
            t = t0 + off * 3
            while t < t1:
                st.tw(f"#{fl}", {"rotation": 30, "svgOrigin": "-34 -106", "duration": 0.16, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, t)
                st.tw(f"#{fr}", {"rotation": -30, "svgOrigin": "34 -106", "duration": 0.16, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, t)
                t += 2.8
        k.anim(fn)
    return svg


def walking_penguin(k, x, y, s, dist):
    gid, fid = k.id("pw"), k.id("pwf")
    put(k, "props", f'<g transform="translate({x:.0f} 0)"><g id="{gid}"><g id="{fid}">{penguin(k, 0, y, s, flap=False)}</g></g></g>')
    patrol(k, gid, fid, dist, 3.4, 0.8, phase=k.rnd.random())


def igloo(k, x, y, s=1.0):
    gid = k.id("ig")
    k.defs_add(grad(gid, ["#ffffff", "#d6e8f6"]))
    rows = ""
    for j, hh in enumerate((-36, -72, -106, -136, -160)):
        w = 170 * math.sqrt(max(0, 1 - (hh / 172) ** 2))
        rows += f'<path d="M{-w:.0f} {hh} Q0 {hh - 8} {w:.0f} {hh}" fill="none" stroke="#b8d4ec" stroke-width="4"/>'
        for i in range(-3, 4):
            xx = i * 46 + (j % 2) * 23
            if abs(xx) < w - 10:
                rows += f'<path d="M{xx} {hh} v{34 if j < 4 else 22}" stroke="#b8d4ec" stroke-width="4"/>'
    dark = "#3a4a7a" if not k.night else "#ffb84a"
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><ellipse cx="0" cy="0" rx="210" ry="26" fill="#a8c8e8" opacity="0.5"/>'
           f'<path d="M-170 0 A170 172 0 0 1 170 0z" fill="url(#{gid})"/>{rows}'
           f'<path d="M60 -160 A170 172 0 0 1 170 0 L120 0 A140 150 0 0 0 60 -160z" fill="#b8d4ec" opacity="0.4"/>'
           f'<path d="M-150 0 L-150 -60 Q-150 -110 -90 -110 Q-30 -110 -30 -60 L-30 0z" fill="#f4f9ff"/>'
           f'<path d="M-130 0 L-130 -54 Q-130 -86 -90 -86 Q-50 -86 -50 -54 L-50 0z" fill="{dark}"/>'
           f'<path d="M-150 -60 Q-150 -110 -90 -110 Q-30 -110 -30 -60" fill="none" stroke="#b8d4ec" stroke-width="4"/></g>')
    if k.night:
        put(k, "lights", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-130 0 L-130 -54 Q-130 -86 -90 -86 Q-50 -86 -50 -54 L-50 0z" fill="#ffb84a" opacity="0.6"/>'
                         f'<circle cx="-90" cy="-40" r="120" fill="#ffc86a" opacity="0.15"/></g>')
    return svg


def iceberg(x, y, s=1.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-200 0 L-150 -90 L-90 -120 L-40 -230 L30 -170 L90 -190 L150 -80 L210 0z" fill="#f4faff"/>'
            f'<path d="M-40 -230 L30 -170 L10 0 L-80 0z" fill="#d8eaf8"/><path d="M90 -190 L150 -80 L210 0 L110 0z" fill="#c4dcf2"/>'
            f'<path d="M-210 0 L220 0 L170 30 L-160 30z" fill="#8ec2e6" opacity="0.7"/></g>')


def floe(k, x, y, s=1.0, dx=200, d=30.0):
    gid = k.id("fl")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gid}"><path d="M-110 0 Q-120 -20 -80 -26 L60 -30 Q120 -24 110 0 Q60 14 -60 12z" fill="#ffffff"/>'
           f'<path d="M-110 0 Q-60 14 60 12 Q110 4 110 0 L110 10 Q60 26 -60 24 Q-110 14 -110 10z" fill="#9ccbe8"/></g></g>')
    k.anim(lambda st, t0, t1: st.tw(f"#{gid}", {"x": dx * (t1 - t0) / d, "duration": t1 - t0, "ease": "none"}, t0))
    yoyo(k, gid, {"y": -5}, 1.5 + k.rnd.uniform(0, 0.6))
    return svg


def seal(k, x, y, s=1.0):
    hid = k.id("sl")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-120 0 Q-100 -50 -20 -56 Q40 -60 70 -40 L70 0z" fill="#9aa8c0"/>'
           f'<path d="M-120 0 Q-150 -10 -170 -30 Q-150 -4 -170 10z" fill="#8a98b0"/><path d="M-40 -10 Q-20 10 10 0" fill="none" stroke="#7a88a0" stroke-width="8" stroke-linecap="round"/>'
           f'<g id="{hid}"><circle cx="70" cy="-70" r="42" fill="#a8b6cc"/><ellipse cx="96" cy="-60" rx="22" ry="16" fill="#c8d2e2"/>'
           f'<circle cx="66" cy="-82" r="7" fill="#1a1a2a"/><circle cx="92" cy="-84" r="7" fill="#1a1a2a"/><circle cx="68" cy="-84" r="2.5" fill="#fff"/>'
           f'<ellipse cx="102" cy="-66" rx="8" ry="6" fill="#2a2a3a"/><path d="M100 -56 l30 -6 M100 -54 l30 4" stroke="#5a6478" stroke-width="2.5"/></g></g>')
    swing(k, hid, 10, "60 -40", 1.1)
    return svg


def aurora(k):
    if not k.night or k.weather == "snow":
        return
    gid = k.id("au")
    k.defs_add(f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b48aff" stop-opacity="0"/>'
               f'<stop offset="0.45" stop-color="#7affc8" stop-opacity="0.55"/><stop offset="1" stop-color="#4affa8" stop-opacity="0"/></linearGradient>')
    out = ""
    ids = []
    for i, (y, a) in enumerate(((210, 50), (260, 40), (230, 60))):
        aid = k.id("aub")
        ids.append(aid)
        d = f"M-200 {y + 140}"
        for j in range(9):
            x = -200 + j * 300
            d += f" Q{x + 150} {y + 140 + (a if j % 2 else -a)} {x + 300} {y + 140}"
        d += f" L2500 {y - 40}"
        for j in range(9, 0, -1):
            x = -200 + j * 300
            d += f" Q{x - 150} {y - 40 + (a if j % 2 else -a)} {x - 300} {y - 40}"
        out += f'<path id="{aid}" d="{d}z" fill="url(#{gid})" opacity="{0.7 - i * 0.15:.2f}"/>'
    put(k, "lights", f'<g opacity="0.75">{out}</g>')

    def fn(st, t0, t1):
        for i, aid in enumerate(ids):
            d = 3.0 + i * 0.7
            st.tw(f"#{aid}", {"x": -240 if i % 2 else 200, "opacity": 0.25, "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "sine.inOut"}, t0)
    k.anim(fn)


def snow_puffs(k, n, y0, y1, layer="props"):
    """little puffs of snow kicked up by the wind"""
    ids = []
    out = ""
    for i in range(n):
        x = k.rnd.uniform(40, 1880)
        if 560 < x < 1360:
            x = k.rnd.choice((k.rnd.uniform(40, 520), k.rnd.uniform(1400, 1880)))
        y = k.rnd.uniform(y0, y1)
        pid = k.id("pf")
        ids.append(pid)
        out += f'<g transform="translate({x:.0f} {y:.0f})"><g id="{pid}" opacity="0">' + "".join(f'<circle cx="{dx}" cy="{dy}" r="{r}" fill="#ffffff"/>' for dx, dy, r in ((0, 0, 14), (16, -8, 10), (-14, -6, 9), (6, -18, 8))) + '</g></g>'
    put(k, layer, out)

    def fn(st, t0, t1):
        for i, pid in enumerate(ids):
            t = t0 + i * 0.7
            while t < t1:
                st.tw(f"#{pid}", {"x": 0, "y": 0, "scale": 0.4, "opacity": 0.95, "transformOrigin": "50% 50%"}, t, "set")
                st.tw(f"#{pid}", {"x": 70, "y": -50, "scale": 1.6, "opacity": 0, "duration": 1.4, "ease": "power1.out"}, t)
                t += 3.0 + (i % 3) * 0.6
    k.anim(fn)


@bgkit.theme("arctic", weathers=("clear", "cloudy", "snow"), arrangements=2)
def arctic(k):
    hz = 640
    k.sky(horizon=hz + 110)
    aurora(k)
    k.far_mountains(hz - 30, ("#d4e2f4", "#b4c8e4") if not k.night else ("#a8b8d8", "#8a9cc4"))
    sea(k, hz, 900, pal=ICE_SEA, rows=4)
    if k.arr == 0:
        put(k, "far", iceberg(1500, hz + 30, 0.75))
        put(k, "mid", floe(k, 380, hz + 70, 0.6, 120) + floe(k, 980, hz + 110, 0.8, -90) + floe(k, 1260, hz + 50, 0.45, 70))
        put(k, "mid", f'<g transform="translate(1000 {hz + 92})">{penguin(k, 0, 0, 0.32, flap=True, waddle=False)}</g>')
        ice_ground(k, 816)
        put(k, "props", igloo(k, 1640, 920, 1.05))
        put(k, "props", penguin(k, 210, 950, 0.95) + penguin(k, 340, 980, 1.0, face=-1) + penguin(k, 280, 1010, 0.6, baby=True))
        walking_penguin(k, 1400, 960, 0.75, 120)
        put(k, "props", '<g transform="translate(470 1000)">' + "".join(f'<circle cx="{dx}" cy="{dy}" r="18" fill="#ffffff" stroke="#c8def2" stroke-width="3"/>' for dx, dy in ((-20, 0), (18, 0), (0, -28))) + '</g>')
    else:
        put(k, "far", iceberg(700, hz + 26, 0.5) + iceberg(1180, hz + 20, 0.35))
        put(k, "mid", floe(k, 1150, hz + 120, 1.0, 60))
        put(k, "mid", seal(k, 1150, hz + 96, 0.55))
        put(k, "mid", floe(k, 1600, hz + 60, 0.5, -80))
        ice_ground(k, 830)
        # tall glacier wall on the left
        put(k, "mid", '<path d="M-20 900 L-20 380 L80 330 L170 360 L240 300 L330 380 L400 470 L440 600 L470 860 z" fill="#e8f4fe"/>'
                      '<path d="M80 330 L170 360 L150 860 L60 860z" fill="#d0e6f8"/><path d="M240 300 L330 380 L400 470 L440 600 L470 860 L330 860z" fill="#bcd8f0"/>'
                      '<path d="M-20 380 L80 330 L170 360 L240 300 L330 380 L400 470 L372 470 L320 410 L240 340 L170 392 L80 360 L-20 410z" fill="#ffffff"/>'
                      '<path d="M120 500 L100 640 M260 470 L240 600 M360 560 L350 700" stroke="#a8cce8" stroke-width="6" stroke-linecap="round"/>')
        put(k, "props", penguin(k, 1560, 960, 1.0, face=-1) + penguin(k, 1700, 940, 0.9) + penguin(k, 1630, 1010, 0.55, baby=True) + penguin(k, 1840, 990, 1.05, face=-1))
        walking_penguin(k, 380, 990, 0.75, 110)
        put(k, "props", '<g transform="translate(1440 1000)"><ellipse rx="70" ry="18" fill="#2a5a9a"/><ellipse rx="70" ry="18" fill="none" stroke="#b8d6ee" stroke-width="8"/>'
                        '<path d="M-20 -4 L-70 -150" stroke="#8a5a34" stroke-width="7" stroke-linecap="round"/><path d="M-70 -150 Q-30 -120 -10 -4" fill="none" stroke="#eee" stroke-width="2"/></g>')
    snow_puffs(k, 5, 860, 1040)


# ============================================================================================ SNOWY VILLAGE
def snow_ground(k, y, wave=20):
    gid = k.id("snw")
    k.defs_add(grad(gid, ["#ffffff", "#eef4fc", "#d8e4f2"]))
    out = f'<path d="{wave_path(y, wave, 4, phase=k.rnd.uniform(0, 6))}" fill="url(#{gid})"/>'
    for _ in range(10):
        x, yy = k.rnd.uniform(0, 1920), k.rnd.uniform(y + 50, 1060)
        out += f'<ellipse cx="{x:.0f}" cy="{yy:.0f}" rx="{k.rnd.uniform(90, 220):.0f}" ry="{k.rnd.uniform(8, 18):.0f}" fill="#c8d8ee" opacity="0.45"/>'
    put(k, "ground", out)
    ids, sp = [], ""
    for i in range(12):
        sid = k.id("ssp")
        ids.append(sid)
        sp += sparkle(k.rnd.uniform(20, 1900), k.rnd.uniform(y + 30, 1070), k.rnd.uniform(6, 10), "#ffffff", sid)
    put(k, "lights" if k.night else "ground", f'<g opacity="{0.5 if k.night else 1}">{sp}</g>')
    twinkle(k, ids, 0.0, 0.5)


def snow_pine(k, x, y, s=1.0, cols=("#2f8a5a", "#3aa06a", "#4ab478")):
    gid = k.id("sp")
    tiers = ""
    for j, (w, top, bot) in enumerate(((150, -230, -40), (120, -330, -150), (86, -420, -250))):
        c = cols[j % 3]
        h = bot - top
        tiers += (f'<path d="M0 {top} L{w} {bot} Q0 {bot + 20} {-w} {bot}z" fill="{c}"/>'
                  f'<path d="M0 {top} L{w * 0.45:.0f} {top + h * 0.45:.0f} Q{w * 0.2:.0f} {top + h * 0.36:.0f} 0 {top + h * 0.46:.0f} Q{-w * 0.2:.0f} {top + h * 0.36:.0f} {-w * 0.45:.0f} {top + h * 0.45:.0f}z" fill="#ffffff"/>'
                  f'<path d="M{-w} {bot} Q{-w * 0.5:.0f} {bot - 14} 0 {bot + 6} Q{w * 0.5:.0f} {bot - 14} {w} {bot} Q{w * 0.5:.0f} {bot + 8} 0 {bot + 18} Q{-w * 0.5:.0f} {bot + 8} {-w} {bot}z" fill="#ffffff"/>')
    svg = f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-16" y="-50" width="32" height="56" fill="#7a4a2a"/><g id="{gid}">{tiers}</g></g>'
    k.sway(gid, 1.2, "0 -40")
    return svg


BULBS = ("#ff5a5f", "#ffd23a", "#4ac0e8", "#7ad84a")


def snow_cottage(k, x, y, s=1.0, wall="#ffd9a8", roof="#d8524a", door="#3a8a5a", lights=True):
    p = k.id("sc")
    win = WIN if k.night else "#bfe6ff"
    smoke = "".join(f'<circle id="{p}s{i}" cx="112" cy="-336" r="{16 + i * 6}" fill="#ffffff" opacity="0.85"/>' for i in range(3))
    icicles = "".join(f'<path d="M{xx} -200 l6 {16 + (xx * 7) % 14} l6 {-16 - (xx * 7) % 14}z" fill="#dff0ff"/>' for xx in range(-176, 170, 22))
    bx = list(range(-170, 180, 34))
    bulbs = "".join(f'<circle id="{p}b{i}" cx="{xx}" cy="{-190 + 8 * math.sin(xx / 40):.0f}" r="7" fill="{BULBS[i % 4]}"/>' for i, xx in enumerate(bx)) if lights else ""
    wire = f'<path d="M-176 -192 ' + " ".join(f"L{xx} {-190 + 8 * math.sin(xx / 40):.0f}" for xx in bx) + ' L176 -192" fill="none" stroke="#3a4a3a" stroke-width="2.5"/>' if lights else ""
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">{smoke}'
           f'<rect x="90" y="-320" width="44" height="90" fill="{mix(roof, "#000000", 0.25)}"/><rect x="84" y="-332" width="56" height="16" rx="8" fill="#ffffff"/>'
           f'<rect x="-170" y="-210" width="340" height="210" rx="8" fill="{wall}"/><rect x="100" y="-210" width="70" height="210" fill="#000" opacity="0.06"/>'
           f'<path d="M-200 -200 L0 -340 L200 -200z" fill="{roof}"/>'
           f'<path d="M-214 -196 L0 -350 L214 -196 Q200 -180 180 -196 Q160 -178 140 -200 L0 -300 L-140 -200 Q-160 -178 -180 -196 Q-200 -180 -214 -196z" fill="#ffffff"/>'
           f'{icicles}'
           f'<rect x="-36" y="-120" width="72" height="120" rx="34" fill="{door}"/><circle cx="20" cy="-58" r="5" fill="#ffd23a"/>'
           f'<circle cx="0" cy="-100" r="16" fill="none" stroke="#3a8a3a" stroke-width="8"/><circle cx="0" cy="-116" r="5" fill="#ff3b3b"/>'
           + "".join(f'<rect x="{wx}" y="-160" width="70" height="66" rx="8" fill="{win}" stroke="#fff" stroke-width="7"/><path d="M{wx + 35} -160 v66 M{wx} -127 h70" stroke="#fff" stroke-width="5"/>'
                     f'<path d="M{wx - 8} -90 Q{wx + 35} -104 {wx + 78} -90 Q{wx + 35} -82 {wx - 8} -90z" fill="#ffffff"/>' for wx in (-140, 70))
           + f'{wire}{bulbs}<path d="M-180 2 Q0 -14 180 2" fill="#ffffff" stroke="#ffffff" stroke-width="10"/></g>')

    def smoke_anim(st, t0, t1):
        for i in range(3):
            st.tw(f"#{p}s{i}", {"y": -150, "x": 40, "scale": 1.9, "opacity": 0, "transformOrigin": "50% 50%", "duration": 2.6, "repeat": rep(t0, t1, 2.6), "ease": "none"}, t0 - i * 0.86)
        if lights:
            for i in range(len(bx)):
                st.tw(f"#{p}b{i}", {"opacity": 0.3, "duration": 0.5, "yoyo": True, "repeat": rep(t0, t1, 0.5), "ease": "steps(1)"}, t0 + (i % 2) * 0.5)
    k.anim(smoke_anim)
    if k.night:
        put(k, "lights", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">'
                         + "".join(f'<rect x="{wx}" y="-160" width="70" height="66" rx="8" fill="{WIN}" opacity="0.75"/><circle cx="{wx + 35}" cy="-127" r="90" fill="{WIN}" opacity="0.14"/>' for wx in (-140, 70))
                         + ("".join(f'<circle cx="{xx}" cy="{-190 + 8 * math.sin(xx / 40):.0f}" r="13" fill="{BULBS[i % 4]}" opacity="0.45"/>' for i, xx in enumerate(bx)) if lights else "")
                         + '</g>')
    return svg


def snowman(k, x, y, s=1.0):
    arm = k.id("sma")
    sc = k.id("smc")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><ellipse cx="0" cy="0" rx="120" ry="20" fill="#c8d8ee" opacity="0.6"/>'
           f'<path d="M-60 -220 L-150 -290 M-128 -272 L-150 -310" stroke="#8a5a34" stroke-width="10" stroke-linecap="round" fill="none"/>'
           f'<g id="{arm}"><path d="M60 -220 L150 -300 M128 -282 L166 -290" stroke="#8a5a34" stroke-width="10" stroke-linecap="round" fill="none"/></g>'
           f'<circle cy="-80" r="100" fill="#ffffff"/><circle cy="-220" r="74" fill="#ffffff"/><circle cy="-330" r="56" fill="#ffffff"/>'
           f'<path d="M50 -20 A100 100 0 0 1 -60 0 A110 110 0 0 0 90 -60z" fill="#dce8f6"/><path d="M40 -160 A74 74 0 0 1 -20 -150 A80 80 0 0 0 66 -200z" fill="#dce8f6"/>'
           f'<path d="M0 -328 L64 -318 L0 -308z" fill="#ff8a00"/><circle cx="-20" cy="-344" r="7" fill="#1a1a2a"/><circle cx="20" cy="-344" r="7" fill="#1a1a2a"/>'
           + "".join(f'<circle cx="{dx}" cy="{-300 + abs(dx) * -0.25:.0f}" r="4" fill="#1a1a2a"/>' for dx in (-24, -12, 0, 12, 24))
           + f'<rect x="-50" y="-394" width="100" height="16" rx="4" fill="#3a3a5a"/><rect x="-34" y="-450" width="68" height="60" rx="6" fill="#3a3a5a"/><rect x="-34" y="-414" width="68" height="12" fill="#e8463e"/>'
           f'<path d="M-62 -276 Q0 -250 62 -276 L66 -256 Q0 -230 -66 -256z" fill="#e8463e"/><g id="{sc}"><path d="M30 -262 L50 -180 L74 -186 L50 -260z" fill="#e8463e"/></g>'
           + "".join(f'<circle cy="{yy}" r="8" fill="#1a1a2a"/>' for yy in (-230, -196, -110, -70)) + '</g>')
    swing(k, arm, 12, "60 -220", 0.7)
    swing(k, sc, 6, "40 -262", 0.6 if k.weather != "snow" else 0.45)
    return svg


def robin(k, x, y, s=1.0):
    gid, hid = k.id("rb"), k.id("rbh")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gid}"><path d="M-4 0 v-12 M6 0 v-12" stroke="#c8864a" stroke-width="3"/>'
           f'<path d="M-30 -30 L-48 -22 L-30 -18z" fill="#6a4a3a"/><ellipse cx="0" cy="-26" rx="28" ry="20" fill="#8a5a44"/><ellipse cx="8" cy="-20" rx="16" ry="13" fill="#ff6a3a"/>'
           f'<g id="{hid}"><circle cx="18" cy="-46" r="14" fill="#8a5a44"/><circle cx="22" cy="-50" r="3" fill="#1a1a2a"/><path d="M30 -46 l10 3 l-10 3z" fill="#ffb02a"/><path d="M14 -40 Q22 -34 30 -40" fill="#ff6a3a"/></g></g></g>')
    off = k.rnd.uniform(0, 1.2)

    def fn(st, t0, t1):
        t = t0 + off
        while t < t1:
            st.tw(f"#{gid}", {"y": -24, "duration": 0.18, "yoyo": True, "repeat": 3, "ease": "power1.out"}, t)
            st.tw(f"#{hid}", {"rotation": 24, "svgOrigin": "16 -36", "duration": 0.2, "yoyo": True, "repeat": 1, "ease": "sine.inOut"}, t + 1.1)
            t += 2.4
    k.anim(fn)
    return svg


def snow_fence(x0, x1, y, col="#c8925a"):
    out = "".join(f'<rect x="{x}" y="{y - 70}" width="16" height="80" rx="4" fill="{col}"/><path d="M{x - 4} {y - 72} Q{x + 8} {y - 88} {x + 20} {y - 72}z" fill="#ffffff"/>' for x in range(int(x0), int(x1), 60))
    return (out + f'<rect x="{x0}" y="{y - 52}" width="{x1 - x0}" height="12" rx="4" fill="{col}"/><rect x="{x0}" y="{y - 24}" width="{x1 - x0}" height="12" rx="4" fill="{col}"/>'
            f'<rect x="{x0}" y="{y - 58}" width="{x1 - x0}" height="8" rx="4" fill="#ffffff"/>')


def chapel(k, x, y, s=1.0):
    bell = k.id("bl")
    win = WIN if k.night else "#bfe6ff"
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-150" y="-200" width="300" height="200" fill="#fff4e8"/>'
           f'<path d="M-170 -196 L0 -300 L170 -196z" fill="#8a6ad8"/><path d="M-180 -190 L0 -310 L180 -190 Q100 -200 0 -270 Q-100 -200 -180 -190z" fill="#ffffff"/>'
           f'<rect x="-60" y="-420" width="120" height="230" fill="#fff4e8"/><path d="M-76 -416 L0 -540 L76 -416z" fill="#8a6ad8"/><path d="M-80 -412 L0 -548 L80 -412 Q0 -440 -80 -412z" fill="#ffffff"/>'
           f'<rect x="-3" y="-600" width="6" height="56" fill="#ffd23a"/><rect x="-18" y="-584" width="36" height="6" fill="#ffd23a"/>'
           f'<path d="M-36 -330 L-36 -390 Q0 -420 36 -390 L36 -330z" fill="#5a4a7a"/>'
           f'<g id="{bell}"><path d="M-20 -350 Q-22 -390 0 -392 Q22 -390 20 -350z" fill="#ffd23a"/><circle cy="-344" r="6" fill="#e8a81a"/></g>'
           f'<path d="M-30 0 L-30 -80 Q0 -110 30 -80 L30 0z" fill="#a0603a"/>'
           + "".join(f'<path d="M{wx - 20} -100 L{wx - 20} -150 Q{wx} -170 {wx + 20} -150 L{wx + 20} -100z" fill="{win}"/>' for wx in (-100, 100))
           + f'<circle cy="-270" r="22" fill="{win}" stroke="#fff" stroke-width="5"/></g>')
    swing(k, bell, 16, "0 -390", 0.8)
    if k.night:
        put(k, "lights", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">' + "".join(f'<path d="M{wx - 20} -100 L{wx - 20} -150 Q{wx} -170 {wx + 20} -150 L{wx + 20} -100z" fill="{WIN}" opacity="0.7"/>' for wx in (-100, 100))
                         + f'<circle cy="-270" r="22" fill="{WIN}" opacity="0.7"/><circle cy="-150" r="200" fill="{WIN}" opacity="0.08"/></g>')
    return svg


def sled(x, y, s=1.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-110 0 L100 0 Q130 0 130 -24" fill="none" stroke="#7a5a4a" stroke-width="8" stroke-linecap="round"/>'
            f'<path d="M-80 0 v-30 M70 0 v-30" stroke="#7a5a4a" stroke-width="8"/><rect x="-110" y="-46" width="220" height="22" rx="8" fill="#e8463e"/>'
            f'<rect x="-60" y="-96" width="60" height="50" rx="4" fill="#4ac0e8"/><path d="M-30 -96 v50 M-60 -71 h60" stroke="#ffd23a" stroke-width="7"/>'
            f'<rect x="10" y="-84" width="50" height="38" rx="4" fill="#7ad84a"/><path d="M35 -84 v38" stroke="#ff5a5f" stroke-width="7"/></g>')


@bgkit.theme("snowy_village", weathers=("clear", "cloudy", "snow"), arrangements=2)
def snowy_village(k):
    k.sky(horizon=760)
    if k.arr == 1:
        aurora(k)
    k.far_mountains(560, ("#d8e4f6", "#bccce8") if not k.night else ("#a8b8d8", "#8a9cc4"))
    k.far_hills(690, ["#f4f8ff", "#e6eef8"])
    if k.arr == 0:
        far = ""
        for i, (fx, fy) in enumerate(((620, 705), (760, 715), (1180, 712), (1300, 700))):
            c = HOUSE_COLS[i * 2 % 8]
            far += (f'<g transform="translate({fx} {fy}) scale(0.32)"><rect x="-100" y="-120" width="200" height="120" fill="{c}"/><path d="M-120 -116 L0 -200 L120 -116z" fill="#ffffff"/>'
                    f'<rect x="-30" y="-80" width="60" height="50" fill="{WIN if k.night else "#bfe6ff"}"/></g>')
        put(k, "far", far)
        put(k, "far", "".join(f'<g transform="translate({px} {py}) scale({ps})"><path d="M0 -200 L70 -20 L-70 -20z" fill="#5a9a7a"/><path d="M0 -200 L30 -120 L-30 -120z" fill="#ffffff"/><rect x="-8" y="-20" width="16" height="20" fill="#7a5a4a"/></g>'
                              for px, py, ps in ((540, 730, 0.5), (880, 720, 0.4), (1080, 724, 0.45), (1420, 720, 0.5))))
        snow_ground(k, 830)
        put(k, "mid", snow_fence(440, 1500, 836))
        put(k, "mid", snow_pine(k, 60, 860, 1.05) + snow_pine(k, 1880, 860, 1.1))
        put(k, "mid", snow_cottage(k, 250, 880, 1.0) + snow_cottage(k, 1680, 870, 0.95, "#c8e0ff", "#3a6ac8", "#d8524a"))
        put(k, "props", snowman(k, 1460, 990, 0.62))
        put(k, "props", robin(k, 700, 778, 0.7) + robin(k, 1180, 778, 0.6))
        put(k, "props", lamp(k, 470, 990, 0.95, "#2a3a5a"))
        put(k, "front", snow_pine(k, -20, 1140, 0.8))
    else:
        # a row of little houses with smoking chimneys far away on the hill
        far = ""
        for i, fx in enumerate((560, 700, 1240, 1380)):
            c = HOUSE_COLS[(i * 3 + 1) % 8]
            far += (f'<g transform="translate({fx} {712 + (i % 2) * 8}) scale(0.34)"><rect x="-100" y="-120" width="200" height="120" fill="{c}"/><path d="M-120 -116 L0 -200 L120 -116z" fill="#ffffff"/>'
                    f'<rect x="-30" y="-80" width="60" height="50" fill="{WIN if k.night else "#bfe6ff"}"/></g>')
        put(k, "far", far)
        snow_ground(k, 840)
        pid = k.id("pd")
        put(k, "mid", f'<ellipse cx="900" cy="870" rx="560" ry="56" fill="#ffffff"/><ellipse cx="900" cy="872" rx="530" ry="44" fill="#b8dcf4"/>'
                      f'<g id="{pid}"><path d="M520 868 L700 856 M760 884 L1000 868 M1080 880 L1260 866" stroke="#ffffff" stroke-width="6" stroke-linecap="round" opacity="0.8"/></g>')
        yoyo(k, pid, {"x": 60, "opacity": 0.3}, 2.0)
        put(k, "mid", snow_pine(k, 80, 880, 1.25) + snow_pine(k, 300, 860, 0.9) + snow_pine(k, 200, 940, 0.7))
        put(k, "mid", chapel(k, 1690, 900, 0.95))
        put(k, "mid", snow_pine(k, 1920, 900, 0.9))
        put(k, "props", snowman(k, 460, 1000, 0.6))
        put(k, "props", sled(1500, 1030, 0.8))
        put(k, "props", robin(k, 1600, 1050, 0.7) + robin(k, 1420, 1060, 0.55))
        put(k, "props", lamp(k, 1250, 965, 0.95, "#2a3a5a"))     # beside the sled, not planted in it


# ============================================================================================ UNDERWATER
UW = {"morning": ("#8eeadc", "#3ab8c6", "#13789a"), "day": ("#6ad6f8", "#2a9ede", "#0e5aa8"),
      "sunset": ("#f4b0a0", "#9a82cc", "#2e4a9c"), "night": ("#2a4c90", "#16306a", "#0a1a46")}
UW_SAND = {"morning": ("#f0dca0", "#c8ac78"), "day": ("#f6dc9c", "#d8b070"), "sunset": ("#f4c8a0", "#c89a80"), "night": ("#8a90b8", "#6a7098")}


def uw_mid(k):
    return UW[k.time][1]


def far_tint(k, c, f=0.55):
    """push a colour back into the water (atmospheric perspective)"""
    return mix(c, uw_mid(k), f)


def water_bg(k):
    cols = UW[k.time]
    gid = k.id("uw")
    k.defs_add(grad(gid, list(cols)))
    k.add("sky", f'<rect width="1920" height="1080" fill="url(#{gid})"/>')
    # the water surface seen from below
    sid = k.id("srf")
    hi = mix(cols[0], "#ffffff", 0.45)
    d = "M-200 0 L2200 0 L2200 40"
    for i in range(24, -1, -1):
        x = -200 + i * 100
        d += f" Q{x + 50} {62 if i % 2 else 30} {x} 40"
    put(k, "sky", f'<g id="{sid}"><path d="{d}z" fill="{hi}" opacity="0.55"/></g>')
    yoyo(k, sid, {"x": 100}, 3.0)
    # light rays from the surface
    rid = k.id("ray")
    op = 0.05 if k.night else 0.1
    rays = "".join(f'<path d="M{x} -20 L{x + 120} -20 L{x + 360} 1080 L{x + 140} 1080z" fill="{"#d8e8ff" if k.night else "#ffffff"}" opacity="{op}"/>' for x in range(-260, 2000, 360))
    put(k, "sky", f'<g id="{rid}">{rays}</g>')
    k.anim(lambda st, t0, t1: st.tw(f"#{rid}", {"x": 70, "opacity": 0.45, "duration": 3.2, "yoyo": True, "repeat": rep(t0, t1, 3.2), "ease": "sine.inOut"}, t0))
    # drifting specks
    ids, sp = [], ""
    for i in range(26):
        pid = k.id("pk")
        ids.append(pid)
        sp += f'<circle id="{pid}" cx="{k.rnd.uniform(0, 1920):.0f}" cy="{k.rnd.uniform(60, 820):.0f}" r="{k.rnd.uniform(1.5, 3.5):.1f}" fill="#ffffff" opacity="0.5"/>'
    k.add("far", sp)

    def drift(st, t0, t1):
        for i, pid in enumerate(ids):
            d = 3 + (i % 4)
            st.tw(f"#{pid}", {"x": 40 if i % 2 else -40, "y": -30, "opacity": 0.1, "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "sine.inOut"}, t0)
    k.anim(drift)


def uw_overlay(k):
    """extra light treatment that ends every underwater theme (on top of all props)"""
    if k.night:
        k.add("props", '<rect width="1920" height="1080" fill="#0a1440" opacity="0.28"/>')
    elif k.time == "sunset":
        gid = k.id("ssov")
        k.defs_add(f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff9a6a" stop-opacity="0.3"/><stop offset="1" stop-color="#6a3a9a" stop-opacity="0.15"/></linearGradient>')
        k.add("props", f'<rect width="1920" height="1080" fill="url(#{gid})"/>')
    elif k.time == "morning":
        k.add("props", '<rect width="1920" height="1080" fill="#7affd8" opacity="0.06"/>')


def seabed(k, y, amp=16):
    cols = UW_SAND[k.time]
    gid = k.id("sb")
    k.defs_add(grad(gid, list(cols)))
    out = f'<path d="{wave_path(y, amp, 4, phase=k.rnd.uniform(0, 6))}" fill="url(#{gid})"/>'
    dk = mix(cols[1], "#7a5a3a", 0.3)
    for _ in range(26):
        x, yy = k.rnd.uniform(0, 1880), k.rnd.uniform(y + 40, 1060)
        w = k.rnd.uniform(40, 90)
        out += f'<path d="M{x:.0f} {yy:.0f} q{w / 4:.0f} -8 {w / 2:.0f} 0 t{w / 2:.0f} 0" fill="none" stroke="{dk}" stroke-width="3" opacity="0.35" stroke-linecap="round"/>'
    for _ in range(60):
        out += f'<circle cx="{k.rnd.uniform(0, 1920):.0f}" cy="{k.rnd.uniform(y + 30, 1075):.0f}" r="{k.rnd.uniform(1.5, 4):.1f}" fill="{dk}" opacity="0.4"/>'
    put(k, "ground", out)


def fish_body(col, stripe, tail_id, eye=True):
    return (f'<g id="{tail_id}"><path d="M-40 0 L-86 -40 Q-74 0 -86 40z" fill="{col}"/></g>'
            f'<path d="M-6 -40 Q20 -74 46 -34z" fill="{stripe}"/><ellipse cx="10" cy="0" rx="62" ry="44" fill="{col}"/>'
            f'<path d="M-4 -38 Q6 0 -4 38" stroke="{stripe}" stroke-width="12" fill="none" stroke-linecap="round"/>'
            f'<path d="M26 -36 Q34 0 26 36" stroke="{stripe}" stroke-width="8" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="8" cy="-20" rx="34" ry="10" fill="#ffffff" opacity="0.22"/><path d="M0 14 Q10 30 24 20" fill="none" stroke="{mix(col, "#000000", 0.2)}" stroke-width="5" stroke-linecap="round"/>'
            + (f'<circle cx="44" cy="-10" r="11" fill="#fff"/><circle cx="47" cy="-10" r="6" fill="#1a1a2a"/><path d="M58 12 Q64 18 56 22" stroke="#1a1a2a" stroke-width="3" fill="none" stroke-linecap="round"/>' if eye else ""))


FISH_COLS = (("#ffb02a", "#ffffff"), ("#ff6fb0", "#ffd23a"), ("#4ad0ff", "#2a6ae8"), ("#9ae05a", "#ffe27a"), ("#b48aff", "#ffffff"), ("#ff7a5a", "#ffe0a0"))


def swim_fish(k, y, s, cols, d, phase, direction=1, layer="mid", far=0.0):
    col, stripe = cols
    if far:
        col, stripe = far_tint(k, col, far), far_tint(k, stripe, far)
    gid, tid, bid = k.id("fs"), k.id("ft"), k.id("fb")
    x0 = -160 if direction > 0 else 2080
    put(k, layer, f'<g transform="translate({x0} {y:.0f})"><g id="{gid}"><g id="{bid}"><g transform="scale({direction * s:.2f} {s:.2f})">{fish_body(col, stripe, tid, eye=far < 0.5)}</g></g></g></g>')
    cross(k, gid, 2240 * direction, d, phase)
    yoyo(k, bid, {"y": -16}, 1.1 + k.rnd.uniform(0, 0.6))
    swing(k, tid, 16, "-40 0", 0.22 + k.rnd.uniform(0, 0.1))


def fish_school(k, y, n, cols, d, phase, direction=1, s=0.28, layer="far", far=0.25):
    col, stripe = cols
    col, stripe = far_tint(k, col, far), far_tint(k, stripe, far)
    gid = k.id("sc")
    body = ""
    tails = []
    for i in range(n):
        dx, dy = (i % 4) * 70 + (i // 4) * 30, (i // 4) * 46 + (i % 2) * 18
        tid = k.id("st")
        tails.append(tid)
        body += f'<g transform="translate({-dx} {dy}) scale({s})">{fish_body(col, stripe, tid)}</g>'
    x0 = -60 if direction > 0 else 1980
    put(k, layer, f'<g transform="translate({x0} {y:.0f}) scale({direction} 1)"><g id="{gid}">{body}</g></g>')
    cross(k, gid, 2400, d, phase, dy=-60)

    def wig(st, t0, t1):
        for i, tid in enumerate(tails):
            st.tw(f"#{tid}", {"rotation": 18, "svgOrigin": "-40 0", "duration": 0.2, "yoyo": True, "repeat": rep(t0, t1, 0.2), "ease": "sine.inOut"}, t0 + i * 0.05)
    k.anim(wig)


def seaweed(k, x, y, h, col, w=20, layer="mid"):
    gid = k.id("wd")
    hi = mix(col, "#ffffff", 0.25)
    svg = (f'<g transform="translate({x:.0f} {y:.0f})"><g id="{gid}"><path d="M0 0 Q{-w * 2} {-h * 0.3:.0f} 0 {-h * 0.5:.0f} Q{w * 2} {-h * 0.7:.0f} 0 {-h} '
           f'Q{w * 1.2:.0f} {-h * 0.7:.0f} {w * 0.7:.0f} {-h * 0.5:.0f} Q{-w:.0f} {-h * 0.3:.0f} {w * 0.9:.0f} 0z" fill="{col}"/>'
           f'<path d="M{w * 0.3:.0f} -10 Q{-w * 1.2:.0f} {-h * 0.3:.0f} {w * 0.3:.0f} {-h * 0.5:.0f}" fill="none" stroke="{hi}" stroke-width="5" stroke-linecap="round" opacity="0.6"/></g></g>')
    sk = 9 + k.rnd.uniform(0, 5)
    d = 1.6 + k.rnd.uniform(0, 0.8)

    def fn(st, t0, t1):
        st.tw(f"#{gid}", {"skewX": -sk, "svgOrigin": "0 0"}, t0, "set")
        st.tw(f"#{gid}", {"skewX": sk, "svgOrigin": "0 0", "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "sine.inOut"}, t0)
    k.anim(fn)
    put(k, layer, svg)


def branch_coral(x, y, s, col):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M0 0 L0 -120 M0 -60 L-50 -110 M0 -80 L50 -140 M-50 -110 L-64 -160 M50 -140 L74 -180 M-50 -110 L-90 -130 M0 -120 L-10 -170" '
            f'stroke="{col}" stroke-width="24" stroke-linecap="round" fill="none"/>'
            f'<path d="M-6 -20 L-6 -110 M-54 -120 L-64 -150" stroke="{mix(col, "#ffffff", 0.3)}" stroke-width="6" stroke-linecap="round" opacity="0.6"/></g>')


def fan_coral(x, y, s, col):
    dk = mix(col, "#000000", 0.2)
    lines = "".join(f'<path d="M0 0 L{140 * math.cos(math.radians(a)):.0f} {-140 * math.sin(math.radians(a)) * 1.1:.0f}" stroke="{dk}" stroke-width="5"/>' for a in range(20, 170, 18))
    arcs = "".join(f'<path d="M{-r} {-r * 0.2:.0f} Q0 {-r * 1.35:.0f} {r} {-r * 0.2:.0f}" fill="none" stroke="{dk}" stroke-width="4"/>' for r in (50, 90, 125))
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-140 -40 Q-150 -150 0 -160 Q150 -150 140 -40 Q70 -10 0 0 Q-70 -10 -140 -40z" fill="{col}"/>'
            f'{lines}{arcs}<rect x="-8" y="-30" width="16" height="30" fill="{dk}"/></g>')


def brain_coral(x, y, s, col):
    dk = mix(col, "#000000", 0.18)
    sq = "".join(f'<path d="M{-80 + i * 32} -20 q8 -24 16 0 t16 0 q8 -24 0 -40" fill="none" stroke="{dk}" stroke-width="5" stroke-linecap="round"/>' for i in range(5))
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-110 0 Q-110 -110 0 -112 Q110 -110 110 0z" fill="{col}"/>{sq}'
            f'<path d="M-70 -70 Q-30 -100 20 -96" fill="none" stroke="#ffffff" stroke-width="8" stroke-linecap="round" opacity="0.35"/></g>')


def tube_coral(x, y, s, col):
    dk = mix(col, "#000000", 0.25)
    out = f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">'
    for dx, h in ((-44, 90), (-14, 140), (16, 110), (46, 70), (2, 60)):
        out += f'<rect x="{dx - 14}" y="{-h}" width="28" height="{h}" rx="14" fill="{col}"/><ellipse cx="{dx}" cy="{-h + 6}" rx="10" ry="6" fill="{dk}"/>'
    return out + '</g>'


def uw_rock(x, y, s, cols=("#8a7aaa", "#6e5e90", "#a898c4")):
    a, b, c = cols
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-170 0 Q-180 -100 -100 -140 Q-20 -180 50 -150 Q150 -130 170 -40 L180 0z" fill="{a}"/>'
            f'<path d="M30 0 Q40 -110 100 -136 Q160 -110 176 -40 L180 0z" fill="{b}"/><path d="M-130 -80 Q-90 -136 -20 -146" fill="none" stroke="{c}" stroke-width="14" stroke-linecap="round"/></g>')


def bubbles(k, x, y, n=7, spread=30, layer="mid", height=760, r=(5, 13)):
    ids = []
    out = f'<g transform="translate({x:.0f} {y:.0f})">'
    for i in range(n):
        bid = k.id("bu")
        ids.append(bid)
        rr = k.rnd.uniform(*r)
        out += (f'<g id="{bid}" opacity="0"><circle cx="{k.rnd.uniform(-spread, spread):.0f}" cy="0" r="{rr:.0f}" fill="#ffffff" fill-opacity="0.15" stroke="#ffffff" stroke-width="3" stroke-opacity="0.8"/>'
                f'<circle cx="0" cy="0" r="{rr * 0.25:.1f}" fill="#fff" transform="translate({-rr * 0.35:.0f} {-rr * 0.35:.0f})"/></g>')
    put(k, layer, out + '</g>')

    def fn(st, t0, t1):
        for i, bid in enumerate(ids):
            d = 3.0 + (i % 4) * 0.5
            t = t0 + i * (d / n) - d
            while t < t1:
                if t + d > t0:
                    st.tw(f"#{bid}", {"y": 0, "x": 0, "opacity": 0.9}, max(t, t0), "set")
                    st.tw(f"#{bid}", {"y": -height, "duration": d, "ease": "none"}, t)
                    st.tw(f"#{bid}", {"x": 24 if i % 2 else -24, "duration": d / 4, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, t)
                t += d
    k.anim(fn)


def jellyfish(k, x, y, s=1.0, col="#ff9ad8"):
    gid, tid = k.id("jf"), k.id("jft")
    hi = mix(col, "#ffffff", 0.4)
    tent = "".join(f'<path d="M{dx} 0 q12 30 0 60 t0 60 t0 50" fill="none" stroke="{col}" stroke-width="7" stroke-linecap="round" opacity="0.8"/>' for dx in (-40, -16, 8, 32))
    body = (f'<g id="{tid}">{tent}</g><path d="M-62 4 Q-66 -76 0 -80 Q66 -76 62 4 Q46 -6 31 6 Q16 -6 0 6 Q-16 -6 -31 6 Q-46 -6 -62 4z" fill="{col}" opacity="0.92"/>'
            f'<ellipse cx="-20" cy="-46" rx="16" ry="10" fill="{hi}" opacity="0.7"/><circle cx="-16" cy="-26" r="5" fill="#3a2a4a"/><circle cx="16" cy="-26" r="5" fill="#3a2a4a"/>'
            f'<path d="M-8 -14 Q0 -8 8 -14" stroke="#3a2a4a" stroke-width="3" fill="none" stroke-linecap="round"/>')
    put(k, "mid", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gid}">{body}</g></g>')
    if k.night:
        gl = k.id("jg")
        put(k, "lights", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gl}"><circle cy="-30" r="110" fill="{col}" opacity="0.22"/><circle cy="-30" r="56" fill="{hi}" opacity="0.35"/></g></g>')
        yoyo(k, gl, {"y": -60, "opacity": 0.5}, 1.8)
    yoyo(k, gid, {"y": -60}, 1.8)
    yoyo(k, tid, {"scaleY": 0.8, "skewX": 8, "transformOrigin": "50% 0%"}, 0.9)


def turtle(k, y, s, d, phase, direction=1, layer="mid", far=0.0):
    gid, fl, fr = k.id("tu"), k.id("tuf"), k.id("tub")
    sh, sk = "#4aa86a", "#8ad87a"
    if far:
        sh, sk = far_tint(k, sh, far), far_tint(k, sk, far)
    body = (f'<g id="{fr}"><path d="M-40 20 Q-90 60 -110 40 Q-80 20 -50 10z" fill="{sk}"/></g>'
            f'<path d="M-120 0 L-150 -6 L-120 12z" fill="{sk}"/>'
            f'<ellipse cx="120" cy="-10" rx="40" ry="30" fill="{sk}"/><circle cx="134" cy="-18" r="6" fill="#1a1a2a"/><path d="M130 0 Q142 6 152 -2" fill="none" stroke="#1a1a2a" stroke-width="3" stroke-linecap="round"/>'
            f'<ellipse cx="0" cy="0" rx="110" ry="58" fill="{sh}"/><ellipse cx="0" cy="18" rx="104" ry="30" fill="{mix(sh, "#ffd27a", 0.4)}"/>'
            + "".join(f'<path d="M{cx - 24} {cy} l12 -18 h24 l12 18 l-12 18 h-24z" fill="{mix(sh, "#ffffff", 0.2)}"/>' for cx, cy in ((-40, -10), (0, -24), (40, -10), (0, 6)))
            + f'<g id="{fl}"><path d="M40 10 Q80 70 30 84 Q20 50 10 20z" fill="{sk}"/></g>')
    x0 = -220 if direction > 0 else 2140
    put(k, layer, f'<g transform="translate({x0} {y:.0f}) scale({direction * s:.2f} {s:.2f})"><g id="{gid}">{body}</g></g>')
    cross(k, gid, 2360 / s, d, phase, dy=-40)
    swing(k, fl, 22, "20 20", 0.8)
    swing(k, fr, 18, "-40 14", 0.8, 0.4)


def octopus(k, x, y, s=1.0, col="#b47aff"):
    gid = k.id("oc")
    dk = mix(col, "#000000", 0.12)
    arms, aids = "", []
    for i in range(6):
        aid = k.id("oa")
        aids.append(aid)
        x0 = -60 + i * 24
        arms += (f'<g id="{aid}"><path d="M{x0} 30 Q{x0 - 30 + i * 6} 110 {x0 - 14 + i * 4} 150 Q{x0 + 6 + i * 2} 162 {x0 + 10} 140 Q{x0 + 10} 90 {x0 + 22} 30z" fill="{dk}"/>'
                 f'<circle cx="{x0 - 6 + i * 4}" cy="120" r="5" fill="#ffc8f0"/><circle cx="{x0 - 2 + i * 3}" cy="96" r="5" fill="#ffc8f0"/></g>')
    body = (f'{arms}<ellipse cx="0" cy="-30" rx="100" ry="96" fill="{col}"/><ellipse cx="-30" cy="-74" rx="26" ry="16" fill="#fff" opacity="0.4"/>'
            f'<circle cx="-34" cy="-30" r="20" fill="#fff"/><circle cx="34" cy="-30" r="20" fill="#fff"/><circle cx="-30" cy="-26" r="11" fill="#1a1a2a"/>'
            f'<circle cx="38" cy="-26" r="11" fill="#1a1a2a"/><circle cx="-26" cy="-32" r="4" fill="#fff"/><circle cx="42" cy="-32" r="4" fill="#fff"/>'
            f'<path d="M-24 14 Q0 34 24 14" stroke="#5a2a8a" stroke-width="6" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="-62" cy="4" rx="16" ry="10" fill="#ff8ab8" opacity="0.6"/><ellipse cx="62" cy="4" rx="16" ry="10" fill="#ff8ab8" opacity="0.6"/>')
    put(k, "props", f'<g transform="translate({x:.0f} {y - 160 * s:.0f}) scale({s:.2f})"><g id="{gid}">{body}</g></g>')
    yoyo(k, gid, {"y": -24, "scaleY": 1.04, "transformOrigin": "50% 100%"}, 1.3)

    def fn(st, t0, t1):
        for i, aid in enumerate(aids):
            x0 = -60 + i * 24 + 11
            st.tw(f"#{aid}", {"rotation": 14 if i % 2 else -14, "svgOrigin": f"{x0} 30", "duration": 0.7 + i * 0.07, "yoyo": True, "repeat": rep(t0, t1, 0.7), "ease": "sine.inOut"}, t0)
    k.anim(fn)


def seahorse(k, x, y, s=1.0, col="#ffc23a"):
    gid = k.id("sh")
    dk = mix(col, "#a05a00", 0.35)
    body = (f'<path d="M0 -120 Q40 -128 50 -100 L90 -104 L88 -88 L50 -84 Q46 -60 20 -50 Q50 -20 30 20 Q14 50 -10 50 Q-40 50 -30 76 Q-20 96 4 90 Q-6 110 -34 100 Q-60 80 -40 50 Q-20 30 -10 0 Q-30 -30 -26 -70 Q-26 -110 0 -120z" fill="{col}"/>'
            f'<path d="M-26 -70 Q-50 -50 -40 -20 Q-30 -40 -22 -40z" fill="{dk}"/>'
            + "".join(f'<path d="M{-24 + j * 2} {-90 + j * 22} l-12 -6" stroke="{dk}" stroke-width="5" stroke-linecap="round"/>' for j in range(5))
            + f'<circle cx="18" cy="-100" r="8" fill="#fff"/><circle cx="20" cy="-100" r="4.5" fill="#1a1a2a"/><path d="M-2 -120 l-6 -16 l14 8z" fill="{dk}"/>')
    put(k, "mid", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gid}">{body}</g></g>')
    yoyo(k, gid, {"y": -40}, 1.6)
    swing(k, gid, 6, "0 0", 1.2)


def anchor(x, y, s=1.0, col="#6a7088"):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f}) rotate(-20)"><circle cy="-220" r="22" fill="none" stroke="{col}" stroke-width="12"/>'
            f'<rect x="-9" y="-200" width="18" height="190" fill="{col}"/><rect x="-60" y="-170" width="120" height="16" rx="8" fill="{col}"/>'
            f'<path d="M-90 -60 Q-80 10 0 10 Q80 10 90 -60" fill="none" stroke="{col}" stroke-width="18" stroke-linecap="round"/>'
            f'<path d="M-104 -50 L-90 -84 L-70 -54z M104 -50 L90 -84 L70 -54z" fill="{col}"/></g>')


def wreck(k, x, y, s=1.0):
    win = "#ffe27a" if k.night else "#3a4a6a"
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f}) rotate(-12)"><path d="M-300 -160 L300 -170 Q280 -40 200 0 L-220 0 Q-290 -60 -300 -160z" fill="#8a5a3a"/>'
           + "".join(f'<path d="M-290 {yy} Q0 {yy + 6} 296 {yy - 8}" fill="none" stroke="#6a4028" stroke-width="6"/>' for yy in (-130, -95, -60, -28))
           + f'<path d="M-310 -170 L310 -180 L304 -160 L-300 -150z" fill="#a8744a"/>'
           + "".join(f'<circle cx="{cx}" cy="-110" r="18" fill="{win}" stroke="#c8a040" stroke-width="6"/>' for cx in (-160, -60, 40, 140))
           + f'<path d="M60 -50 L120 -10 L40 0z" fill="#2a3a5a" opacity="0.8"/>'
           f'<rect x="-40" y="-420" width="20" height="250" fill="#7a4a2a" transform="rotate(14 -30 -170)"/><path d="M-60 -360 L60 -340" stroke="#7a4a2a" stroke-width="12" transform="rotate(14 -30 -170)"/>'
           f'<path d="M-20 -330 Q40 -300 30 -230 L-20 -240z" fill="#e8dcc0" opacity="0.7" transform="rotate(14 -30 -170)"/></g>')
    if k.night:
        put(k, "lights", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f}) rotate(-12)">' + "".join(f'<circle cx="{cx}" cy="-110" r="40" fill="#ffe27a" opacity="0.25"/>' for cx in (-160, -60, 40, 140)) + '</g>')
    return svg


def glow_plankton(k, n=24):
    if not k.night:
        return
    ids, out = [], ""
    for i in range(n):
        pid = k.id("gp")
        ids.append(pid)
        out += f'<g id="{pid}"><circle cx="{k.rnd.uniform(0, 1920):.0f}" cy="{k.rnd.uniform(80, 1000):.0f}" r="{k.rnd.uniform(3, 6):.1f}" fill="#9affe8"/></g>'
    put(k, "lights", f'<g opacity="0.85">{out}</g>')
    twinkle(k, ids, 0.1, 0.7)


def anemone(k, x, y, s=1.0, col="#ff8ac8", tip="#ffd0f0", fish=True):
    out = f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><ellipse cx="0" cy="0" rx="90" ry="26" fill="{mix(col, "#6a2a6a", 0.4)}"/>'
    tids = []
    for i in range(13):
        a = -160 + i * (140 / 12)
        tid = k.id("an")
        tids.append(tid)
        ex, ey = 130 * math.cos(math.radians(a)) * 0.8, 130 * math.sin(math.radians(a))
        out += (f'<g id="{tid}"><path d="M{ex * 0.2:.0f} -10 Q{ex * 0.6:.0f} {ey * 0.5 - 20:.0f} {ex:.0f} {ey:.0f}" fill="none" stroke="{col}" stroke-width="16" stroke-linecap="round"/>'
                f'<circle cx="{ex:.0f}" cy="{ey:.0f}" r="9" fill="{tip}"/></g>')
    out += '</g>'

    def fn(st, t0, t1):
        for i, tid in enumerate(tids):
            st.tw(f"#{tid}", {"rotation": 8 if i % 2 else -8, "svgOrigin": "0 -10", "duration": 1.1 + (i % 3) * 0.2, "yoyo": True, "repeat": rep(t0, t1, 1.1), "ease": "sine.inOut"}, t0 + i * 0.05)
    k.anim(fn)
    put(k, "props", out)
    if fish:
        gid, fid, tid = k.id("cf"), k.id("cff"), k.id("cft")
        cf = (f'<g id="{tid}"><path d="M-40 0 L-86 -40 Q-74 0 -86 40z" fill="#ff8a1a"/></g><ellipse cx="10" cy="0" rx="62" ry="40" fill="#ff8a1a"/>'
              f'<path d="M-10 -38 Q2 0 -10 38 M34 -32 Q42 0 34 32" stroke="#ffffff" stroke-width="16" fill="none"/>'
              f'<path d="M-10 -38 Q2 0 -10 38 M34 -32 Q42 0 34 32" stroke="#2a1a1a" stroke-width="20" fill="none" opacity="0.15"/>'
              f'<circle cx="50" cy="-10" r="9" fill="#fff"/><circle cx="52" cy="-10" r="5" fill="#1a1a2a"/>')
        put(k, "props", f'<g transform="translate({x - 70 * s:.0f} {y - 150 * s:.0f}) scale({0.5 * s:.2f})"><g id="{gid}"><g id="{fid}">{cf}</g></g></g>')
        patrol(k, gid, fid, 260, 1.8, 0.5)
        swing(k, tid, 18, "-40 0", 0.2)


def manta(k, y, s, d, phase, direction=1):
    gid, wid = k.id("mr"), k.id("mrw")
    c = far_tint(k, "#3a4a7a", 0.45)
    hi = mix(c, "#ffffff", 0.18)
    body = (f'<path d="M-60 0 Q-140 4 -230 -6" fill="none" stroke="{c}" stroke-width="6" stroke-linecap="round"/>'
            f'<g id="{wid}"><path d="M110 0 Q70 -30 20 -60 Q-20 -110 -40 -190 Q-60 -80 -80 -20 Q-90 0 -80 20 Q-60 80 -40 190 Q-20 110 20 60 Q70 30 110 0z" fill="{c}"/>'
            f'<path d="M80 -6 Q30 -30 -10 -70 Q-30 -120 -36 -160 Q-46 -70 -60 -20z" fill="{hi}" opacity="0.6"/></g>'
            f'<path d="M104 -14 Q130 -24 128 -6 M104 14 Q130 24 128 6" fill="none" stroke="{c}" stroke-width="10" stroke-linecap="round"/>'
            f'<circle cx="84" cy="-22" r="5" fill="#ffffff" opacity="0.8"/><circle cx="84" cy="22" r="5" fill="#ffffff" opacity="0.8"/>')
    x0 = -260 if direction > 0 else 2180
    # seen from above-ish: rotate so it reads as gliding sideways
    put(k, "far", f'<g transform="translate({x0} {y:.0f}) scale({direction * s:.2f} {s * 0.8:.2f})"><g id="{gid}">{body}</g></g>')
    cross(k, gid, 2440 / s, d, phase, dy=-80)
    yoyo(k, wid, {"scaleY": 0.55, "transformOrigin": "50% 50%"}, 1.1)


def starfish(x, y, s, col):
    return f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">{star_shape(0, -20, 26, col)}<circle cx="-6" cy="-24" r="3" fill="#fff" opacity="0.6"/><circle cx="6" cy="-18" r="3" fill="#fff" opacity="0.6"/></g>'


@bgkit.theme("under_sea", times=("morning", "day", "sunset", "night"), weathers=("clear",), arrangements=2, kind="underwater")
def under_sea(k):
    water_bg(k)
    # far reef silhouettes for depth
    fc = far_tint(k, "#7a6aa8", 0.6)
    put(k, "far", f'<path d="M-20 860 L-20 720 Q120 640 260 700 Q360 600 520 690 Q640 660 720 760 L720 860z" fill="{fc}"/>'
                  f'<path d="M1240 860 L1260 740 Q1400 650 1520 720 Q1640 620 1800 690 Q1900 680 1960 720 L1960 860z" fill="{fc}"/>')
    fish_school(k, 300, 9, FISH_COLS[2], 26, k.rnd.random(), 1)
    swim_fish(k, 420, 0.55, FISH_COLS[1], 14, k.rnd.random(), -1, far=0.35)
    if k.arr == 0:
        seabed(k, 830)
        put(k, "mid", uw_rock(220, 880, 1.2) + uw_rock(430, 870, 0.6, ("#7a8aa8", "#5e6e90", "#98a8c4")))
        for x, h, c in ((80, 420, "#2fb84a"), (150, 300, "#3fc85a"), (330, 360, "#2aa04a"), (470, 250, "#4ad06a")):
            seaweed(k, x, 900, h, c)
        put(k, "mid", branch_coral(1520, 900, 1.1, "#ff7a8a") + fan_coral(1720, 890, 1.0, "#ffb03a") + tube_coral(1860, 900, 1.0, "#b47aff"))
        seaweed(k, 1640, 920, 280, "#2fb84a")
        seaweed(k, 1900, 930, 380, "#3fc85a")
        put(k, "props", chest(k, 1450, 1010, 0.9) + starfish(260, 1030, 1.0, "#ff8a5a") + starfish(1720, 1050, 0.8, "#ffd23a"))
        bubbles(k, 1440, 920, 6, 20, "props", 820)
        bubbles(k, 300, 840, 6, 40, "mid", 780)
        put(k, "props", crab(k, 430, 1040, 0.55, walk=130, col="#ff5a4a"))
        jellyfish(k, 300, 330, 0.8, "#ff9ad8")
        jellyfish(k, 1620, 240, 0.6, "#b49aff")
        swim_fish(k, 560, 0.9, FISH_COLS[0], 11, k.rnd.random(), 1)
        swim_fish(k, 210, 0.7, FISH_COLS[3], 13, k.rnd.random(), -1)
        put(k, "front", '<g opacity="0.95">' + branch_coral(40, 1110, 0.8, "#ff5a8a") + '</g>')
    else:
        seabed(k, 840)
        put(k, "mid", wreck(k, 260, 900, 0.95))
        seaweed(k, 470, 920, 300, "#2fb84a")
        seaweed(k, 60, 940, 360, "#3fc85a")
        put(k, "mid", anchor(560, 940, 0.6))
        for x, h, c in ((1540, 460, "#2aa04a"), (1610, 360, "#3fc85a"), (1820, 520, "#2fb84a"), (1890, 400, "#4ad06a")):
            seaweed(k, x, 920, h, c)
        put(k, "mid", brain_coral(1700, 920, 0.9, "#ff9a6a"))
        octopus(k, 1640, 1010, 0.75)
        seahorse(k, 1450, 620, 0.7)
        turtle(k, 200, 0.75, 22, k.rnd.random(), 1)
        put(k, "props", starfish(1460, 1040, 0.9, "#ff6a8a") + starfish(380, 1040, 0.8, "#ffd23a"))
        bubbles(k, 200, 820, 7, 50, "mid", 780)
        bubbles(k, 1660, 860, 5, 20, "props", 800)
        swim_fish(k, 520, 0.85, FISH_COLS[5], 12, k.rnd.random(), -1)
        swim_fish(k, 360, 0.6, FISH_COLS[4], 10, k.rnd.random(), 1)
        put(k, "front", '<g opacity="0.95">' + tube_coral(1880, 1110, 0.9, "#ff8a3a") + '</g>')
    glow_plankton(k)
    uw_overlay(k)


@bgkit.theme("coral_reef", times=("morning", "day", "sunset", "night"), weathers=("clear",), arrangements=2, kind="underwater")
def coral_reef(k):
    water_bg(k)
    # colourful reef wall far behind the stage
    far = ""
    x = -40
    while x < 1960:
        c = far_tint(k, k.rnd.choice(("#ff7a8a", "#ffb03a", "#b47aff", "#4ad0c0", "#ff9ad8")), 0.62)
        kind = k.rnd.randrange(3)
        yy = 800 + k.rnd.uniform(-20, 20)
        far += (branch_coral(x, yy, 0.7, c) if kind == 0 else fan_coral(x, yy, 0.6, c) if kind == 1 else brain_coral(x, yy, 0.6, c))
        x += k.rnd.uniform(80, 150)
    put(k, "far", f'<path d="M-20 860 L-20 760 Q480 720 960 770 Q1440 720 1960 760 L1960 860z" fill="{far_tint(k, "#9a7ab8", 0.6)}"/>{far}')
    manta(k, 260, 0.9, 30, k.rnd.random(), 1 if k.arr == 0 else -1)
    fish_school(k, 420, 12, FISH_COLS[0], 22, k.rnd.random(), -1, s=0.25, far=0.3)
    seabed(k, 846)
    rc = ("#9a7aa8", "#7a5a90", "#b89ac8")
    if k.arr == 0:
        # rock arch on the right, covered in coral
        put(k, "mid", f'<path d="M1440 900 Q1420 640 1560 560 Q1700 480 1830 560 Q1960 640 1960 900 L1860 900 Q1860 720 1740 690 Q1640 680 1600 760 Q1570 820 1580 900z" fill="{rc[0]}"/>'
                      f'<path d="M1700 520 Q1830 540 1900 640 Q1960 760 1960 900 L1880 900 Q1880 720 1780 640z" fill="{rc[1]}"/>'
                      f'<path d="M1500 650 Q1560 570 1680 548" fill="none" stroke="{rc[2]}" stroke-width="18" stroke-linecap="round"/>')
        put(k, "mid", branch_coral(1560, 590, 0.6, "#ff5a8a") + tube_coral(1700, 548, 0.7, "#ffd23a") + fan_coral(1850, 600, 0.6, "#4ad0c0"))
        put(k, "mid", uw_rock(240, 920, 1.3, rc) + brain_coral(130, 900, 0.8, "#ff9a6a") + fan_coral(350, 830, 0.8, "#ff6fb0") + tube_coral(470, 920, 0.9, "#b47aff"))
        seaweed(k, 40, 940, 380, "#2fb84a")
        anemone(k, 1500, 1010, 0.9)
        put(k, "props", brain_coral(1760, 1030, 0.8, "#7ad84a") + branch_coral(1880, 1040, 0.8, "#ffb03a") + starfish(330, 1040, 0.9, "#ff5a5a"))
        turtle(k, 180, 0.8, 24, k.rnd.random(), -1)
        swim_fish(k, 560, 0.85, FISH_COLS[4], 11, k.rnd.random(), 1)
        swim_fish(k, 330, 0.65, FISH_COLS[2], 9, k.rnd.random(), -1)
        bubbles(k, 1700, 860, 6, 30, "mid", 780)
        bubbles(k, 200, 820, 5, 30, "mid", 760)
        put(k, "front", fan_coral(60, 1120, 0.8, "#ff6f91"))
    else:
        # tall rock pillar on the left, low reef shelf on the right
        put(k, "mid", f'<path d="M-20 920 L-20 300 Q60 220 160 260 Q260 300 300 420 Q340 560 330 720 Q360 820 420 920z" fill="{rc[0]}"/>'
                      f'<path d="M160 260 Q260 300 300 420 Q340 560 330 720 Q360 820 420 920 L250 920 Q280 700 250 520 Q230 380 160 260z" fill="{rc[1]}"/>'
                      f'<path d="M20 330 Q80 270 150 280" fill="none" stroke="{rc[2]}" stroke-width="18" stroke-linecap="round"/>')
        put(k, "mid", tube_coral(90, 300, 0.7, "#ff8a3a") + branch_coral(200, 290, 0.5, "#ffd23a") + fan_coral(300, 520, 0.6, "#ff6fb0") + brain_coral(330, 730, 0.6, "#7ad84a"))
        put(k, "mid", uw_rock(1720, 930, 1.4, rc) + branch_coral(1560, 900, 0.9, "#ff5a8a") + fan_coral(1720, 760, 0.9, "#ffb03a") + tube_coral(1880, 780, 0.8, "#4ad0ff"))
        seaweed(k, 1480, 930, 300, "#3fc85a")
        seaweed(k, 1900, 940, 420, "#2aa04a")
        anemone(k, 470, 1010, 0.85, "#ffb03a", "#fff0b0")
        put(k, "props", brain_coral(130, 1040, 0.8, "#ff7ac8") + starfish(1520, 1050, 0.9, "#ff8a3a") + starfish(1640, 1030, 0.7, "#b47aff"))
        jellyfish(k, 1500, 280, 0.6, "#ffb0e0")
        seahorse(k, 420, 640, 0.6, "#ff9ad8")
        swim_fish(k, 520, 0.9, FISH_COLS[3], 12, k.rnd.random(), -1)
        swim_fish(k, 240, 0.7, FISH_COLS[5], 10, k.rnd.random(), 1)
        bubbles(k, 1700, 820, 6, 40, "mid", 760)
        put(k, "front", branch_coral(1890, 1120, 0.8, "#ff5a8a"))
    glow_plankton(k)
    uw_overlay(k)


# ============================================================================================ POOL
POOL = ("#86eef8", "#3ac6ea", "#22a6da")


def pool_water(k, top, bot, xt0, xt1, xb0, xb1):
    """pool seen from its long side: water trapezoid, tiled far wall, coping, caustics"""
    gid = k.id("pw")
    cols = POOL if not k.night else ("#4ab8e0", "#2a8ac8", "#1a6ab0")
    k.defs_add(grad(gid, list(cols)))
    poly = f"M{xt0} {top} L{xt1} {top} L{xb1} {bot} L{xb0} {bot}z"
    out = (f'<path d="M{xt0 - 26} {top - 18} L{xt1 + 26} {top - 18} L{xb1 + 40} {bot + 16} L{xb0 - 40} {bot + 16}z" fill="#f6f6fa"/>'
           f'<path d="{poly}" fill="url(#{gid})"/>'
           f'<rect x="{xt0}" y="{top}" width="{xt1 - xt0}" height="20" fill="#2a9ad0" opacity="0.45"/>'
           + "".join(f'<rect x="{x}" y="{top}" width="3" height="20" fill="#ffffff" opacity="0.4"/>' for x in range(int(xt0), int(xt1), 30)))
    # lane lines on the floor (converging)
    for i in range(1, 6):
        f = i / 6
        xa, xb = xt0 + (xt1 - xt0) * f, xb0 + (xb1 - xb0) * f
        out += f'<path d="M{xa:.0f} {top + 26} L{xb:.0f} {bot - 4}" stroke="#1a6ab0" stroke-width="{6 + 6 * f:.0f}" opacity="0.18"/>'
    cid = k.id("cs")
    caus = ""
    for _ in range(26):
        yy = k.rnd.uniform(top + 30, bot - 10)
        f = (yy - top) / (bot - top)
        x0 = xt0 + (xb0 - xt0) * f
        x1 = xt1 + (xb1 - xt1) * f
        x = k.rnd.uniform(x0 + 20, x1 - 120)
        w = 40 + 60 * f
        caus += f'<path d="M{x:.0f} {yy:.0f} q{w / 4:.0f} {-8 - 6 * f:.0f} {w / 2:.0f} 0 t{w / 2:.0f} 0" fill="none" stroke="#ffffff" stroke-width="{3 + 3 * f:.1f}" stroke-linecap="round" opacity="0.6"/>'
    clip = k.id("pcl")
    out += f'<clipPath id="{clip}"><path d="{poly}"/></clipPath><g clip-path="url(#{clip})"><g id="{cid}">{caus}</g></g>'
    out += f'<path d="M{xb0 - 40} {bot + 16} L{xb1 + 40} {bot + 16}" stroke="#d8d8e4" stroke-width="8"/>'
    k.anim(lambda st, t0, t1: st.tw(f"#{cid}", {"x": 50, "opacity": 0.4, "duration": 2.2, "yoyo": True, "repeat": rep(t0, t1, 2.2), "ease": "sine.inOut"}, t0))
    put(k, "mid", out)
    if k.night:
        lt = "".join(f'<ellipse cx="{x}" cy="{top + 30}" rx="60" ry="16" fill="#bff8ff" opacity="0.7"/><ellipse cx="{x}" cy="{top + 50}" rx="200" ry="50" fill="#7ae8ff" opacity="0.18"/>'
                     for x in range(int(xt0 + 200), int(xt1 - 100), 420))
        put(k, "lights", f'<g clip-path="url(#{clip})">{lt}</g>')


def deck(k, y, col="#f4e2c4", line="#e2c8a0"):
    out = f'<rect x="-20" y="{y}" width="1960" height="{1100 - y}" fill="{col}"/>'
    rows = [y]
    h = 26
    while rows[-1] < 1080:
        rows.append(rows[-1] + h)
        h *= 1.3
    for a in rows:
        out += f'<rect x="-20" y="{a:.0f}" width="1960" height="3" fill="{line}"/>'
    for i in range(-14, 15):
        out += f'<path d="M{960 + i * 70} {y} L{960 + i * 250} 1080" stroke="{line}" stroke-width="3"/>'
    return out


def float_ring(k, x, y, s=1.0, col="#ff7ab8", spr=True):
    gid = k.id("rg")
    dots = "".join(f'<rect x="{50 * math.cos(a) - 4:.0f}" y="{16 * math.sin(a) - 12:.0f}" width="10" height="4" rx="2" fill="{c}" transform="rotate({30 * i} {50 * math.cos(a):.0f} {16 * math.sin(a) - 10:.0f})"/>'
                   for i, (a, c) in enumerate(zip([j * 0.7 for j in range(9)], ["#ffd23a", "#4ac0e8", "#ffffff", "#7ad84a"] * 3))) if spr else ""
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gid}"><ellipse cx="0" cy="4" rx="96" ry="30" fill="#000" opacity="0.08"/>'
           f'<path d="M-90 -10 A90 34 0 1 0 90 -10 A90 34 0 1 0 -90 -10z M-36 -12 A36 12 0 1 1 36 -12 A36 12 0 1 1 -36 -12z" fill="{col}" fill-rule="evenodd"/>'
           f'<path d="M-90 -10 A90 34 0 0 1 90 -10" fill="none" stroke="{mix(col, "#ffffff", 0.4)}" stroke-width="10" opacity="0.7"/>{dots}</g></g>')
    yoyo(k, gid, {"y": -8, "rotation": 3, "svgOrigin": "0 0"}, 1.3 + k.rnd.uniform(0, 0.5))
    return svg


def rubber_duck(k, x, y, s=1.0):
    gid = k.id("rd")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gid}"><path d="M-50 -10 Q-56 -50 -10 -50 Q30 -50 50 -30 Q60 0 30 6 L-40 6 Q-56 0 -50 -10z" fill="#ffd23a"/>'
           f'<circle cx="16" cy="-66" r="30" fill="#ffd23a"/><path d="M40 -66 Q66 -64 60 -54 Q50 -50 40 -56z" fill="#ff8a1a"/><circle cx="24" cy="-74" r="5" fill="#1a1a2a"/>'
           f'<path d="M-30 -30 Q-10 -20 10 -34" fill="none" stroke="#f0b81a" stroke-width="6" stroke-linecap="round"/></g></g>')
    swing(k, gid, 8, "0 0", 1.1)
    return svg


def flamingo_float(k, x, y, s=1.0):
    gid = k.id("fm")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gid}"><ellipse cx="0" cy="0" rx="110" ry="34" fill="#ff8ac0"/><ellipse cx="0" cy="-8" rx="70" ry="16" fill="#ffb0d8"/>'
           f'<path d="M70 -10 Q110 -60 90 -120 Q76 -160 100 -176 Q130 -186 136 -160" fill="none" stroke="#ff8ac0" stroke-width="26" stroke-linecap="round"/>'
           f'<path d="M130 -170 L160 -150 L136 -150z" fill="#3a2a3a"/><circle cx="114" cy="-172" r="5" fill="#1a1a2a"/>'
           f'<path d="M-90 -20 Q-120 -60 -100 -70 Q-80 -50 -70 -24z" fill="#ff7ab0"/></g></g>')
    yoyo(k, gid, {"y": -8}, 1.5)
    swing(k, gid, 4, "0 0", 1.9)
    return svg


def lounger(x, y, s=1.0, col="#4ac0e8", towel="#ff8a8a"):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-130 0 L-120 -40 M120 0 L110 -40 M-80 -40 L-90 0" stroke="#d8d8e4" stroke-width="8" stroke-linecap="round"/>'
            f'<path d="M-140 -40 L80 -40 L150 -130 L170 -120 L100 -24 L-140 -24z" fill="{col}"/>'
            + "".join(f'<path d="M{-120 + i * 30} -40 v16" stroke="#fff" stroke-width="5" opacity="0.6"/>' for i in range(7))
            + f'<path d="M-60 -42 L40 -42 L70 -80 L60 -84 L30 -48 L-60 -48z" fill="{towel}"/></g>')


def string_lights(k, x0, x1, y, sag=60, n=16):
    """garland of coloured bulbs across the top of the picture; they glow at night"""
    pts = [(x0 + (x1 - x0) * i / (n - 1), y + sag * (1 - (2 * i / (n - 1) - 1) ** 2)) for i in range(n)]
    out = f'<path d="M{x0} {y} Q{(x0 + x1) / 2} {y + sag * 2} {x1} {y}" fill="none" stroke="#3a3a4a" stroke-width="3"/>'
    ids, glow = [], ""
    for i, (x, yy) in enumerate(pts):
        c = BULBS[i % 4]
        out += f'<rect x="{x - 4:.0f}" y="{yy - 2:.0f}" width="8" height="8" fill="#3a3a4a"/><ellipse cx="{x:.0f}" cy="{yy + 14:.0f}" rx="8" ry="12" fill="{c}"/>'
        if k.night:
            gid = k.id("sl")
            ids.append(gid)
            glow += f'<g id="{gid}"><circle cx="{x:.0f}" cy="{yy + 14:.0f}" r="26" fill="{c}" opacity="0.4"/><ellipse cx="{x:.0f}" cy="{yy + 14:.0f}" rx="8" ry="12" fill="{mix(c, "#ffffff", 0.5)}"/></g>'
    put(k, "props", out)
    if k.night:
        put(k, "lights", glow)
        twinkle(k, ids, 0.45, 0.6)


def pool_house(k, x, y, s=1.0):
    aw = k.id("ph")
    win = WIN if k.night else "#bfe6ff"
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-200" y="-240" width="400" height="240" rx="6" fill="#fff8ec"/>'
           f'<rect x="-210" y="-262" width="420" height="26" rx="6" fill="#4ac0e8"/>'
           f'<rect x="-160" y="-190" width="120" height="100" rx="8" fill="{win}" stroke="#fff" stroke-width="8"/>'
           f'<rect x="30" y="-200" width="110" height="200" rx="8" fill="#4ac0e8"/><circle cx="120" cy="-100" r="6" fill="#fff"/>'
           f'<g id="{aw}"><path d="M-180 -200 L-20 -200 L0 -150 L-200 -150z" fill="#ffffff"/>'
           + "".join(f'<path d="M{-180 + j * 40} -200 L{-160 + j * 40} -200 L{-150 + j * 40} -150 L{-200 + j * 50} -150z" fill="#ff7a8a"/>' for j in range(0, 4, 2))
           + "".join(f'<path d="M{-200 + j * 50} -150 q25 22 50 0" fill="{"#ff7a8a" if j % 2 == 0 else "#ffffff"}"/>' for j in range(4)) + '</g>'
           f'<rect x="-200" y="-14" width="400" height="14" fill="#000" opacity="0.06"/></g>')
    yoyo(k, aw, {"skewX": 4, "transformOrigin": "50% 0%"}, 0.8 if k.weather == "windy" else 1.6)
    if k.night:
        put(k, "lights", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-160" y="-190" width="120" height="100" rx="8" fill="{WIN}" opacity="0.7"/><circle cx="-100" cy="-140" r="130" fill="{WIN}" opacity="0.14"/></g>')
    return svg


def ladder(x, y, s=1.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">'
            + "".join(f'<path d="M{dx} 30 L{dx} -60 Q{dx} -100 {dx - 40} -100 Q{dx - 70} -100 {dx - 70} -70" fill="none" stroke="#c8d0dc" stroke-width="12" stroke-linecap="round"/>'
                      f'<path d="M{dx - 3} 20 L{dx - 3} -60" stroke="#ffffff" stroke-width="4" opacity="0.7"/>' for dx in (0, 90))
            + '<path d="M0 0 h90 M0 26 h90" stroke="#c8d0dc" stroke-width="8"/></g>')


def diving_board(k, x, y, s=1.0):
    bid = k.id("db")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M0 0 L0 -60 L60 -60 L80 0z" fill="#c8d0dc"/>'
           f'<g id="{bid}"><rect x="-280" y="-78" width="330" height="18" rx="9" fill="#4ac0e8"/><rect x="-280" y="-78" width="330" height="6" rx="3" fill="#ffffff" opacity="0.6"/></g></g>')

    def fn(st, t0, t1):
        t = t0 + 0.3
        while t < t1:
            st.tw(f"#{bid}", {"rotation": -4, "svgOrigin": "40 -70", "duration": 0.12, "yoyo": True, "repeat": 5, "ease": "sine.inOut"}, t)
            t += 2.6
    k.anim(fn)
    return svg


def water_slide(k, x, y, s=1.0):
    fid = k.id("wf")
    path = "M80 -420 Q300 -420 260 -300 Q220 -180 380 -160 Q520 -150 560 -40"
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">'
           f'<path d="M-20 0 L-20 -430 M80 0 L80 -430" stroke="#c8d0dc" stroke-width="12"/>' + "".join(f'<path d="M-20 {-40 - j * 50} h100" stroke="#c8d0dc" stroke-width="8"/>' for j in range(8))
           + f'<rect x="-40" y="-450" width="140" height="22" rx="8" fill="#ff5a5f"/><path d="M-40 -450 v-40 M100 -450 v-40 M-40 -490 h140" stroke="#ff5a5f" stroke-width="8"/>'
           f'<path d="M300 -250 v250 M460 -150 v150" stroke="#c8d0dc" stroke-width="12"/>'
           f'<path d="{path}" fill="none" stroke="#ffb02a" stroke-width="64" stroke-linecap="round"/>'
           f'<path d="{path}" fill="none" stroke="#ffd23a" stroke-width="40" stroke-linecap="round"/>'
           f'<path id="{fid}" d="{path}" fill="none" stroke="#bff4ff" stroke-width="16" stroke-linecap="round" stroke-dasharray="40 50" opacity="0.9"/></g>')
    k.anim(lambda st, t0, t1: st.tw(f"#{fid}", {"strokeDashoffset": -360 * (t1 - t0), "duration": t1 - t0, "ease": "none"}, t0))
    return svg


def fountain(k, x, y, s=1.0, n=3):
    ids = []
    out = f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">'
    for i in range(n):
        jid = k.id("jt")
        ids.append(jid)
        dx = -260 + i * 60
        out += f'<path id="{jid}" d="M{i * 30} 0 Q{dx / 2 + i * 15:.0f} -240 {dx} 40" fill="none" stroke="#c8f6ff" stroke-width="10" stroke-linecap="round" stroke-dasharray="10 26" opacity="0.9"/>'
    out += '<rect x="-10" y="-14" width="90" height="30" rx="10" fill="#c8d0dc"/></g>'

    def fn(st, t0, t1):
        for jid in ids:
            st.tw(f"#{jid}", {"strokeDashoffset": -150 * (t1 - t0), "duration": t1 - t0, "ease": "none"}, t0)
    k.anim(fn)
    return out


def potted_palm(k, x, y, s=1.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">{k.tree(0, -60, 0.42, "palm")}'
            f'<path d="M-60 -80 L60 -80 L46 0 L-46 0z" fill="#e88a5a"/><rect x="-66" y="-90" width="132" height="18" rx="6" fill="#f0a070"/></g>')


@bgkit.theme("pool", weathers=("clear", "cloudy", "windy"), arrangements=2)
def pool(k):
    k.sky(horizon=700)
    if k.arr == 0:
        k.far_trees(640, ("#6abb52", "#58a846"))
        put(k, "far", '<rect x="-20" y="610" width="1960" height="60" fill="#f4eadc"/><rect x="-20" y="610" width="1960" height="10" fill="#4ac0e8"/>')
        put(k, "mid", pool_house(k, 330, 676, 0.85))
        put(k, "mid", k.tree(1640, 680, 0.75, "palm") + k.tree(1840, 690, 0.95, "palm"))
        put(k, "mid", '<rect x="-20" y="666" width="1960" height="40" fill="#f4e2c4"/>')
        pool_water(k, 706, 800, 160, 1760, 40, 1880)
        put(k, "mid", diving_board(k, 1700, 704, 0.9))
        put(k, "mid", float_ring(k, 760, 752, 0.75) + rubber_duck(k, 1180, 770, 0.45) + beach_ball(k, 430, 760, 0.6, bounce=10, d=1.4, spin=20))
        put(k, "ground", deck(k, 816))
        put(k, "props", ladder(1480, 808, 0.8))
        put(k, "props", umbrella(k, 250, 1000, 0.9, ("#4ac0e8", "#ffffff")) + lounger(170, 1020, 0.9) + lounger(400, 1060, 0.8, "#ff8a8a", "#ffd23a"))
        put(k, "props", potted_palm(k, 1820, 1020, 1.0))
        put(k, "props", '<g transform="translate(1620 1030)"><rect x="-70" y="-24" width="140" height="24" rx="8" fill="#ff8a8a"/><rect x="-64" y="-46" width="128" height="22" rx="8" fill="#4ac0e8"/><rect x="-58" y="-66" width="116" height="20" rx="8" fill="#ffd23a"/></g>')
        string_lights(k, 380, 1600, 430, 60, 14)      # from the pool house to the palms, below the sky
    else:
        k.far_hills(640, ["#a8dc80", "#94cc6c"], 1)
        put(k, "far", '<rect x="-20" y="620" width="1960" height="50" fill="#ffffff"/>' + "".join(f'<rect x="{x}" y="590" width="16" height="80" rx="4" fill="#ffffff"/>' for x in range(0, 1920, 60)))
        put(k, "mid", k.tree(1500, 690, 0.7, "palm") + k.tree(1700, 700, 0.9, "palm") + k.tree(1880, 690, 0.75, "palm"))
        put(k, "mid", f'<g>{k.bush(1300, 680, 0.6, ("#4fae3c", "#5fbf4a", "#78d562"))}{k.bush(700, 680, 0.5, ("#4fae3c", "#5fbf4a", "#78d562"))}</g>')
        put(k, "mid", '<rect x="-20" y="666" width="1960" height="40" fill="#cfe8f4"/>')
        pool_water(k, 706, 806, 400, 1980, 300, 2000)
        put(k, "mid", water_slide(k, 70, 806, 0.95))
        put(k, "mid", fountain(k, 1820, 700, 0.9))
        put(k, "mid", flamingo_float(k, 1120, 760, 0.6) + float_ring(k, 700, 772, 0.7, "#ffd23a") + rubber_duck(k, 1480, 760, 0.4))
        put(k, "ground", deck(k, 822, "#d8eef8", "#b8d8ea"))
        put(k, "props", lounger(1600, 1020, 0.9, "#ffd23a", "#4ac0e8") + umbrella(k, 1720, 1066, 0.72, ("#ff8a3a", "#ffffff")) + potted_palm(k, 1880, 1060, 0.9))
        put(k, "props", '<g transform="translate(420 1030)"><path d="M-80 0 L80 0 L70 -20 L-70 -20z" fill="#ff8ac0"/><path d="M-70 -20 Q-40 -50 0 -46 Q40 -50 70 -20z" fill="#ffb0d8"/></g>')
        if k.night:
            put(k, "props", lamp(k, 300, 1000, 0.9, "#3a4a6a") + lamp(k, 1460, 1000, 0.9, "#3a4a6a"))
        else:
            put(k, "props", beach_ball(k, 300, 1010, 0.7, bounce=70, d=0.55))


# ============================================================================================ LAKE DOCK
def pine_row(k, y, col, n=40, h=(80, 150)):
    out = ""
    x = -30
    while x < 1960:
        hh = k.rnd.uniform(*h)
        w = hh * 0.36
        out += f'<path d="M{x:.0f} {y - hh:.0f} L{x + w:.0f} {y + 4} L{x - w:.0f} {y + 4}z" fill="{col}"/>'
        x += k.rnd.uniform(24, 46)
    return out


def dock_h(k, x0, top, bot, face=30, col="#c8925a"):
    """long wooden dock running across the picture (planks seen from above, a front face, posts in the water)"""
    dk = mix(col, "#000000", 0.28)
    out = ""
    for x in range(int(x0) + 40, 1960, 220):
        out += f'<rect x="{x - 14}" y="{bot}" width="28" height="{1100 - bot}" fill="{mix(col, "#000000", 0.4)}"/>'
    out += f'<path d="M{x0} {top} L1960 {top} L1960 {bot} L{x0 - 30} {bot}z" fill="{col}"/>'
    xx = x0
    i = 0
    while xx < 1960:
        out += f'<path d="M{xx:.0f} {top} L{xx - 30:.0f} {bot}" stroke="{dk}" stroke-width="3" opacity="0.55"/>'
        if i % 2:
            out += f'<path d="M{xx:.0f} {top} L{xx + 60:.0f} {top} L{xx + 30:.0f} {bot} L{xx - 30:.0f} {bot}z" fill="#ffffff" opacity="0.06"/>'
        xx += 60
        i += 1
    out += f'<rect x="{x0 - 30}" y="{bot}" width="{1990 - x0}" height="{face}" fill="{dk}"/>'
    out += f'<rect x="{x0}" y="{top - 4}" width="{1960 - x0}" height="8" fill="{mix(col, "#ffffff", 0.2)}"/>'
    return out


def reeds(k, x, y, s=1.0, n=6, col="#5aa84a"):
    out = f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">'
    for i in range(n):
        gid = k.id("rd")
        dx = (i - n / 2) * 18
        h = 160 + (i * 37) % 90
        cat = (f'<rect x="{dx - 7:.0f}" y="{-h - 50}" width="14" height="50" rx="7" fill="#8a5a34"/><path d="M{dx:.0f} {-h - 50} v-20" stroke="{col}" stroke-width="4"/>') if i % 2 == 0 else ""
        out += (f'<g id="{gid}"><path d="M{dx:.0f} 0 Q{dx + 6:.0f} {-h / 2:.0f} {dx:.0f} {-h}" fill="none" stroke="{col}" stroke-width="6" stroke-linecap="round"/>{cat}'
                f'<path d="M{dx:.0f} -10 Q{dx + 40:.0f} {-h * 0.4:.0f} {dx + 50:.0f} {-h * 0.7:.0f}" fill="none" stroke="{mix(col, "#ffffff", 0.15)}" stroke-width="8" stroke-linecap="round"/></g>')
        k.sway(gid, 3.0, f"{dx:.0f} 0", 1.8 + (i % 3) * 0.3)
    return out + '</g>'


def duck(k, x, y, s=1.0, col="#ffffff", head="#3a9a5a", dist=300, d=6.0):
    gid, fid, hid = k.id("du"), k.id("duf"), k.id("duh")
    body = (f'<g id="{fid}"><path d="M-50 -20 Q-60 -50 -30 -40 Q0 -36 30 -30 Q60 -24 50 0 Q30 14 -20 10 Q-56 6 -50 -20z" fill="{col}"/>'
            f'<path d="M-30 -20 Q0 -30 30 -10" fill="none" stroke="{mix(col, "#8a8aa0", 0.4)}" stroke-width="6" stroke-linecap="round"/>'
            f'<g id="{hid}"><path d="M30 -30 Q30 -60 44 -70" fill="none" stroke="{head}" stroke-width="14" stroke-linecap="round"/><circle cx="48" cy="-72" r="16" fill="{head}"/>'
            f'<path d="M60 -72 L82 -66 L60 -62z" fill="#ffb02a"/><circle cx="52" cy="-76" r="3.5" fill="#1a1a2a"/></g></g>'
            f'<path d="M-60 8 Q0 20 60 8" fill="none" stroke="#ffffff" stroke-width="4" opacity="0.6"/>')
    put(k, "mid", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{gid}">{body}</g></g>')
    patrol(k, gid, fid, dist / s, d, 1.0, phase=k.rnd.random())
    yoyo(k, gid, {"y": -4}, 0.9)

    off = k.rnd.uniform(0.5, 2)

    def dip(st, t0, t1):
        t = t0 + off
        while t < t1:
            st.tw(f"#{hid}", {"rotation": 40, "svgOrigin": "30 -30", "duration": 0.3, "yoyo": True, "repeat": 1, "ease": "power1.inOut"}, t)
            t += 4.0
    k.anim(dip)


def jumping_fish(k, x, y, s=1.0, period=3.8, delay=0.8, col="#ffb03a"):
    cid, gid, rid = k.id("jcl"), k.id("jf"), k.id("jfr")
    tid = k.id("jft")
    put(k, "mid", f'<clipPath id="{cid}"><rect x="-20" y="0" width="1960" height="{y:.0f}"/></clipPath><g clip-path="url(#{cid})">'
                  f'<g transform="translate({x:.0f} {y + 40:.0f}) scale({s:.2f})"><g id="{gid}"><g id="{rid}"><g transform="scale(0.5)">{fish_body(col, "#ffffff", tid)}</g></g></g></g></g>')
    sp = splash(k, x + 130 * s, y + 4, 0.35 * s, delay + 1.0, period)
    put(k, "mid", sp)
    rid2 = k.id("jri")
    put(k, "mid", f'<ellipse id="{rid2}" cx="{x:.0f}" cy="{y + 4:.0f}" rx="10" ry="3" fill="none" stroke="#ffffff" stroke-width="3" opacity="0"/>')

    def fn(st, t0, t1):
        t = t0 + delay
        while t < t1:
            st.tw(f"#{gid}", {"x": 0, "y": 0}, t, "set")
            st.tw(f"#{rid}", {"rotation": -50, "svgOrigin": "0 0"}, t, "set")
            st.tw(f"#{gid}", {"x": 130, "duration": 1.0, "ease": "none"}, t)
            st.tw(f"#{gid}", {"y": -120, "duration": 0.5, "ease": "power1.out"}, t)
            st.tw(f"#{gid}", {"y": 0, "duration": 0.5, "ease": "power1.in"}, t + 0.5)
            st.tw(f"#{rid}", {"rotation": 50, "svgOrigin": "0 0", "duration": 1.0, "ease": "none"}, t)
            st.tw(f"#{rid2}", {"attr": {"rx": 10, "ry": 3}, "opacity": 0.9}, t, "set")
            st.tw(f"#{rid2}", {"attr": {"rx": 70, "ry": 14}, "opacity": 0, "duration": 1.2, "ease": "power1.out"}, t)
            t += period
    k.anim(fn)


def lantern_post(k, x, y, s=1.0):
    lid = k.id("ln")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-10" y="-240" width="20" height="240" fill="#7a4a2a"/><path d="M0 -236 h50 v20" stroke="#3a3a4a" stroke-width="6" fill="none"/>'
           f'<g id="{lid}"><rect x="34" y="-216" width="32" height="44" rx="6" fill="{"#ffd86a" if k.night or k.time == "sunset" else "#e8f2ff"}" stroke="#3a3a4a" stroke-width="5"/>'
           f'<path d="M30 -216 L50 -232 L70 -216z" fill="#3a3a4a"/></g></g>')
    swing(k, lid, 5, "50 -216", 1.4)
    if k.night or k.time == "sunset":
        put(k, "lights", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><circle cx="50" cy="-194" r="{90 if k.night else 50}" fill="#ffd86a" opacity="{0.22 if k.night else 0.15}"/><circle cx="50" cy="-194" r="14" fill="#fff4c0" opacity="0.8"/></g>')
    return svg


def fishing_rod(k, x, y, bx, by, s=1.0):
    bid = k.id("bob")
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M0 0 L-150 -230" stroke="#5a3a2a" stroke-width="8" stroke-linecap="round"/>'
           f'<circle cx="-30" cy="-46" r="12" fill="#8a8a9a"/><rect x="-14" y="-10" width="28" height="20" rx="4" fill="#3a4a6a"/></g>'
           f'<path d="M{x - 150 * s:.0f} {y - 230 * s:.0f} Q{(x - 150 * s + bx) / 2:.0f} {by - 40:.0f} {bx:.0f} {by - 8:.0f}" fill="none" stroke="#f4f4f4" stroke-width="2"/>'
           f'<g id="{bid}"><circle cx="{bx:.0f}" cy="{by - 8:.0f}" r="9" fill="#ff5a5f"/><path d="M{bx - 9:.0f} {by - 8:.0f} a9 9 0 0 0 18 0z" fill="#ffffff"/></g>')
    yoyo(k, bid, {"y": 6}, 0.7)
    return svg


def campfire(k, x, y, s=1.0):
    lit = (k.night or k.time == "sunset") and k.weather != "rain"     # no blazing fire in the rain
    stones = "".join(f'<ellipse cx="{70 * math.cos(a):.0f}" cy="{16 * math.sin(a):.0f}" rx="20" ry="13" fill="{"#9a96a8" if i % 2 else "#86829a"}"/>' for i, a in enumerate([j * 0.7 for j in range(9)]))
    logs = '<rect x="-56" y="-22" width="112" height="22" rx="11" fill="#8a5a34" transform="rotate(14)"/><rect x="-56" y="-22" width="112" height="22" rx="11" fill="#7a4a2a" transform="rotate(-14)"/>'
    svg = f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">{stones}{logs}</g>'
    if lit:
        f1, f2, gl = k.id("cf"), k.id("cf"), k.id("cfg")
        sparks = [k.id("spk") for _ in range(5)]
        fl = (f'<g transform="translate({x:.0f} {y - 14 * s:.0f}) scale({s:.2f})"><circle id="{gl}" cy="-40" r="150" fill="#ffb84a" opacity="0.22"/>'
              f'<g id="{f1}"><path d="M-46 0 Q-60 -60 -20 -90 Q-20 -60 0 -50 Q-6 -110 30 -140 Q30 -90 50 -70 Q60 -30 46 0z" fill="#ff7a2a"/></g>'
              f'<g id="{f2}"><path d="M-26 0 Q-34 -40 -8 -60 Q-4 -40 8 -36 Q6 -76 26 -90 Q30 -50 34 -30 Q36 -10 26 0z" fill="#ffd23a"/></g>'
              + "".join(f'<circle id="{sp}" cx="{(i - 2) * 12}" cy="-60" r="4" fill="#ffe27a" opacity="0"/>' for i, sp in enumerate(sparks)) + '</g>')
        put(k, "lights", fl)

        def fn(st, t0, t1):
            st.tw(f"#{f1}", {"scaleY": 1.18, "scaleX": 0.9, "transformOrigin": "50% 100%", "duration": 0.22, "yoyo": True, "repeat": rep(t0, t1, 0.22), "ease": "sine.inOut"}, t0)
            st.tw(f"#{f2}", {"scaleY": 0.85, "scaleX": 1.1, "transformOrigin": "50% 100%", "duration": 0.17, "yoyo": True, "repeat": rep(t0, t1, 0.17), "ease": "sine.inOut"}, t0)
            st.tw(f"#{gl}", {"scale": 1.12, "opacity": 0.3, "transformOrigin": "50% 50%", "duration": 0.5, "yoyo": True, "repeat": rep(t0, t1, 0.5), "ease": "sine.inOut"}, t0)
            for i, sp in enumerate(sparks):
                t = t0 + i * 0.3
                while t < t1:
                    st.tw(f"#{sp}", {"x": 0, "y": 0, "opacity": 1}, t, "set")
                    st.tw(f"#{sp}", {"x": (i - 2) * 14, "y": -170, "opacity": 0, "duration": 1.3, "ease": "power1.out"}, t)
                    t += 1.5
        k.anim(fn)
    else:
        sm = [k.id("csm") for _ in range(3)]
        put(k, "props", f'<g transform="translate({x:.0f} {y - 20 * s:.0f}) scale({s:.2f})">' + "".join(f'<circle id="{i}" r="{12 + j * 5}" fill="#e8e8f0" opacity="0.7"/>' for j, i in enumerate(sm)) + '</g>')

        def fn2(st, t0, t1):
            for j, i in enumerate(sm):
                st.tw(f"#{i}", {"y": -170, "x": 30, "scale": 1.8, "opacity": 0, "transformOrigin": "50% 50%", "duration": 2.6, "repeat": rep(t0, t1, 2.6), "ease": "none"}, t0 - j * 0.86)
        k.anim(fn2)
    return svg


def canoe(x, y, s=1.0, col="#e8573a"):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-170 -30 Q0 10 170 -30 Q140 20 0 24 Q-140 20 -170 -30z" fill="{col}"/>'
            f'<path d="M-166 -26 Q0 8 166 -26" fill="none" stroke="#ffd23a" stroke-width="6"/><path d="M60 -10 L150 -80" stroke="#c8925a" stroke-width="8" stroke-linecap="round"/><ellipse cx="156" cy="-86" rx="12" ry="22" fill="#c8925a" transform="rotate(50 156 -86)"/></g>')


def lily_pads(k, x, y, s=1.0, frog=True):
    out = f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">'
    for dx, dy, r in ((0, 0, 50), (90, 16, 36), (-80, 20, 30)):
        out += f'<path d="M{dx} {dy} L{dx + r} {dy - 6} A{r} {r * 0.36:.0f} 0 1 1 {dx + r * 0.9:.0f} {dy + 8}z" fill="#5ab84a"/><path d="M{dx} {dy} L{dx + r} {dy - 6}" stroke="#3a8a3a" stroke-width="3"/>'
    out += '<circle cx="90" cy="6" r="10" fill="#ff9ad0"/><circle cx="90" cy="6" r="5" fill="#ffd23a"/>'
    if frog:
        fid = k.id("fg")
        out += (f'<g id="{fid}"><ellipse cx="-4" cy="-18" rx="30" ry="22" fill="#7ad84a"/><circle cx="-18" cy="-40" r="11" fill="#7ad84a"/><circle cx="10" cy="-40" r="11" fill="#7ad84a"/>'
                f'<circle cx="-18" cy="-42" r="5" fill="#1a1a2a"/><circle cx="10" cy="-42" r="5" fill="#1a1a2a"/><path d="M-16 -18 Q-4 -10 8 -18" stroke="#2a6a2a" stroke-width="3" fill="none" stroke-linecap="round"/>'
                f'<ellipse cx="-4" cy="-10" rx="18" ry="10" fill="#c8f0a0"/></g>')

        def hop(st, t0, t1):
            t = t0 + 1.0
            while t < t1:
                st.tw(f"#{fid}", {"y": -50, "duration": 0.25, "yoyo": True, "repeat": 1, "ease": "power1.out"}, t)
                t += 2.8
        k.anim(hop)
    return out + '</g>'


@bgkit.theme("lake_dock", weathers=("clear", "cloudy", "windy", "rain"), arrangements=2)
def lake_dock(k):
    hz = 640 if k.arr == 0 else 660
    k.sky(horizon=hz + 110)
    k.far_mountains(hz - 40, ("#a8c4e0", "#8eb0d4") if not k.night else ("#7a8cb8", "#6a7cac"))
    sea(k, hz, 1080, pal=LAKE, rows=5, rdepth=830 if k.arr == 0 else 850)
    fc = "#3a8a5a" if not k.night else "#2a5a4a"
    put(k, "far", pine_row(k, hz + 2, fc, h=(70, 130)) + f'<g opacity="0.25" transform="translate(0 {2 * hz + 8}) scale(1 -0.5) translate(0 {-hz})">{pine_row(k, hz, fc, h=(70, 130))}</g>')
    put(k, "far", f'<rect x="-20" y="{hz}" width="1960" height="6" fill="{mix(fc, "#000000", 0.2)}"/>')
    rain_ripples(k, hz + 40, 1060, 14)
    if k.arr == 0:
        far_sail(k, 1100, hz + 40, 0.4, hull="#ffd23a")
        duck(k, 640, 770, 0.7, dist=320, d=7.0)
        duck(k, 1100, 790, 0.5, "#c8a070", "#8a5a3a", dist=-200, d=6.0)
        jumping_fish(k, 1240, 742, 1.0, 4.2, 1.0)
        put(k, "mid", rowboat(k, 1720, 818, 0.8, col="#ff5a5f", inner="#c8865a"))
        put(k, "mid", '<path d="M1600 800 Q1640 820 1660 806" fill="none" stroke="#d8b878" stroke-width="4"/>')
        # left shore with reeds, lily pads in the shallows
        put(k, "ground", '<path d="M-20 1100 L-20 800 Q160 770 300 800 Q400 820 440 1100z" fill="#7ac84a"/><path d="M-20 820 Q160 788 300 816" fill="none" stroke="#9ade6a" stroke-width="10" stroke-linecap="round"/>'
                         '<path d="M300 800 Q400 820 440 1100 L410 1100 Q380 830 290 810z" fill="#c8a878"/>')
        put(k, "mid", lily_pads(k, 510, 800, 0.8))
        put(k, "ground", dock_h(k, 380, 830, 1006))
        put(k, "ground", '<rect x="1586" y="760" width="26" height="80" rx="6" fill="#8a5a34"/><rect x="1846" y="760" width="26" height="80" rx="6" fill="#8a5a34"/>')
        put(k, "props", fishing_rod(k, 1540, 960, 1420, 800, 0.9) + bucket(1600, 990, 0.6, "#4ac0e8", "#8ad8ff"))
        put(k, "props", lantern_post(k, 1870, 1000, 1.0))
        put(k, "props", reeds(k, 90, 900, 1.0, 7) + reeds(k, 300, 860, 0.8, 5))
        put(k, "front", reeds(k, 30, 1110, 1.2, 6, "#4a9a3a"))
        if k.night:
            k.fireflies(12)
    else:
        put(k, "far", '<g transform="translate(560 676) scale(0.4)">' + canoe(0, 0, 1.0, "#ffd23a") + '</g>')
        duck(k, 760, 780, 0.6, dist=300, d=7.0)
        jumping_fish(k, 1100, 740, 0.9, 4.0, 0.6, "#ff8a5a")
        # pier running out into the lake on the right
        posts = "".join(f'<rect x="{x - 8}" y="{y}" width="16" height="{h}" fill="#6a4028"/>' for x, y, h in ((1500, 860, 60), (1770, 860, 60), (1540, 790, 40), (1730, 790, 40), (1570, 740, 30), (1700, 740, 30)))
        planks = "".join(f'<path d="M{1480 + (1600 - 1480) * f:.0f} {860 - 150 * f:.0f} L{1790 - (1790 - 1680) * f:.0f} {860 - 150 * f:.0f}" stroke="#8a5a34" stroke-width="{3 - 1.5 * f:.1f}" opacity="0.6"/>' for f in [i / 14 for i in range(15)])
        put(k, "mid", posts + '<path d="M1600 710 L1680 710 L1790 860 L1480 860z" fill="#c8925a"/>' + planks + '<path d="M1480 860 L1790 860 L1790 874 L1480 874z" fill="#8a5a34"/>')
        put(k, "mid", rowboat(k, 1400, 780, 0.55, col="#4ac0e8", inner="#c8865a"))
        put(k, "mid", '<path d="M1460 770 Q1500 790 1540 780" fill="none" stroke="#d8b878" stroke-width="3"/>')
        k.ground(850, ("#9adc64", "#5fb63e"))
        put(k, "ground", '<path d="M-20 862 Q480 836 960 858 Q1440 836 1960 862" fill="none" stroke="#c8b088" stroke-width="16" opacity="0.6"/>')
        put(k, "mid", k.tree(150, 880, 1.05, "round"))
        put(k, "props", campfire(k, 420, 1000, 0.9))
        put(k, "props", '<g transform="translate(300 1030)"><rect x="-60" y="-26" width="120" height="26" rx="13" fill="#8a5a34"/><circle cx="-60" cy="-13" r="13" fill="#c8925a"/></g>')
        put(k, "props", canoe(1700, 1030, 0.8))
        put(k, "props", reeds(k, 1880, 880, 0.9, 6) + reeds(k, 1430, 870, 0.6, 4))
        put(k, "front", k.bush(1960, 1110, 1.0))
        k.butterflies(2)
        if k.night:
            k.fireflies(16)
