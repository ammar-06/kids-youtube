"""Background library, part 2 (story engine format: back_svg, front_svg, plus animate(st, p, t0, t1)).
Every scene has moving parts. Most have variants (time of day / season), so one function gives several looks.

    kitchen(p)            stove with bubbling pot + steam, ticking clock, window, fridge with magnets
    bathroom(p)           tub with bubbles rising, rubber duck bobbing, dripping tap, tiles
    bedroom(p, night)     bed, toys, window; night: moon + twinkling stars + glowing nightlight
    playground(p)         swings that swing, slide, seesaw that rocks, sandpit, trees, clouds
    forest(p, season)     tall trees with swaying tops; season = summer | autumn (falling leaves) | winter (snow)
    snow(p)               snowy hill, snowman, pine trees, falling snow, sledge track
    jungle(p)             giant leaves, vines swinging, waterfall, parrot flying, butterflies
    space(p)              stars, planets turning, rocket with flame, shooting stars
    city(p, night)        city street, buildings with windows lighting up, bus driving by, traffic light
    party(p)              birthday party: balloons bobbing, bunting, cake with flickering candles, confetti
    farmyard(p)           red barn, windmill, fence, hay bales, tractor, sun, chickens pecking
    rainbowland(p)        dreamy candy land: rainbow, cotton-candy clouds, lollipop trees, sparkles
"""
import math
import random

from scenes_beach import S, grad, cloud, sun

LIB = {}


def reg(name, variants=None):
    def deco(fn):
        LIB[name] = (fn, variants or [None])
        return fn
    return deco


def stars(p, n, rnd, ymax=520, col="#fff"):
    return "".join(f'<circle id="{p}st{k}" cx="{rnd.uniform(0, 1920):.0f}" cy="{rnd.uniform(10, ymax):.0f}" r="{rnd.uniform(2, 5):.1f}" fill="{col}"/>' for k in range(n))


def twinkle(st, p, n, t0, t1):
    for k in range(0, n, 2):
        st.tw(f"#{p}st{k}", {"opacity": 0.25, "duration": 0.5 + (k % 5) * 0.2, "yoyo": True, "repeat": int((t1 - t0) / 0.5), "ease": "sine.inOut"}, t0 + (k % 7) * 0.13)


def window(p, x, y, w, h, night=False):
    sky = (grad(p + "wsk", [(0, "#14194a"), (1, "#4a3a9a")]) if night else grad(p + "wsk", [(0, "#8fd3ff"), (1, "#dff4ff")]))
    inner = (f'<circle cx="{w * 0.72:.0f}" cy="{h * 0.3:.0f}" r="{h * 0.14:.0f}" fill="#fff6d0"/>' if night else
             f'{cloud(p + "wc", w * 0.3, h * 0.35, 0.5)}<circle cx="{w * 0.78:.0f}" cy="{h * 0.25:.0f}" r="{h * 0.12:.0f}" fill="#ffd84a"/>')
    return (f'<g transform="translate({x} {y})"><rect x="-14" y="-14" width="{w + 28}" height="{h + 28}" rx="18" fill="#fff"/>'
            f'<clipPath id="{p}wcl"><rect width="{w}" height="{h}" rx="10"/></clipPath><defs>{sky}</defs>'
            f'<g clip-path="url(#{p}wcl)"><rect width="{w}" height="{h}" fill="url(#{p}wsk)"/>{inner}'
            f'<path d="M0 {h * 0.78:.0f} Q{w * 0.3:.0f} {h * 0.66:.0f} {w * 0.6:.0f} {h * 0.76:.0f} Q{w * 0.8:.0f} {h * 0.7:.0f} {w} {h * 0.75:.0f} L{w} {h} L0 {h}z" fill="{"#2a3a5a" if night else "#8ed36a"}"/></g>'
            f'<rect x="{w / 2 - 7:.0f}" y="0" width="14" height="{h}" fill="#fff"/><rect x="0" y="{h / 2 - 7:.0f}" width="{w}" height="14" fill="#fff"/></g>')


def floor_boards(y0, col, line):
    return (f'<rect x="0" y="{y0}" width="1920" height="{1080 - y0}" fill="{col}"/>'
            + "".join(f'<rect x="0" y="{y}" width="1920" height="3" fill="{line}" opacity="0.6"/>' for y in range(y0 + 30, 1080, 40)))


# ================================================================================ kitchen
@reg("kitchen")
def kitchen(p, v=None):
    tiles = "".join(f'<rect x="{x}" y="{y}" width="58" height="58" fill="{"#fff" if (x // 60 + y // 60) % 2 else "#d8f0ec"}"/>' for x in range(0, 1920, 60) for y in range(420, 640, 60))
    stove = (f'<g transform="translate(640 600)"><rect x="-180" y="0" width="360" height="300" rx="16" fill="#e8e8f0"/><rect x="-150" y="80" width="300" height="180" rx="12" fill="#2a2a3a"/>'
             f'<rect x="-130" y="100" width="260" height="140" rx="10" fill="#ff8a3a" opacity="0.25"/>'
             + "".join(f'<circle cx="{x}" cy="30" r="12" fill="#5a5a6a"/>' for x in (-110, -40, 40, 110)) +
             f'<g transform="translate(0 -10)"><rect x="-110" y="-110" width="220" height="110" rx="20" fill="#ff5a5f"/><rect x="-130" y="-120" width="260" height="22" rx="10" fill="#e8444a"/>'
             f'<rect x="-150" y="-80" width="30" height="16" rx="8" fill="#e8444a"/><rect x="120" y="-80" width="30" height="16" rx="8" fill="#e8444a"/></g>'
             + "".join(f'<g transform="translate({x} -140)"><path id="{p}stm{k}" d="M0 0 Q-20 -40 0 -80 Q20 -120 0 -160" fill="none" stroke="#fff" stroke-width="16" stroke-linecap="round" opacity="0.7"/></g>'
                       for k, x in enumerate((-50, 10, 60))) + '</g>')
    fridge = ('<g transform="translate(1560 320)"><rect x="-150" y="0" width="300" height="580" rx="30" fill="#bfe6ff"/><rect x="-150" y="200" width="300" height="10" fill="#8ac0e8"/>'
              '<rect x="110" y="60" width="14" height="100" rx="7" fill="#8ac0e8"/><rect x="110" y="260" width="14" height="140" rx="7" fill="#8ac0e8"/>'
              '<circle cx="-60" cy="90" r="22" fill="#ff5a5f"/><rect x="-10" y="260" width="80" height="60" rx="6" fill="#fff"/><path d="M0 300 l20 -20 20 14 20 -24" stroke="#1f8fff" stroke-width="5" fill="none"/>'
              '<path d="M-90 380 l12 -24 12 24z" fill="#ffd23a"/></g>')
    clock = (f'<g transform="translate(1320 200)"><circle r="70" fill="#fff" stroke="#2fb84a" stroke-width="12"/><rect id="{p}cm" x="-4" y="-52" width="8" height="52" rx="4" fill="#3a2a5a"/>'
             f'<rect id="{p}ch" x="-5" y="-34" width="10" height="34" rx="5" fill="#ff5a5f"/><circle r="8" fill="#3a2a5a"/></g>')
    shelf = ('<g transform="translate(180 300)"><rect x="-60" y="0" width="320" height="20" rx="6" fill="#c98a5a"/>'
             '<rect x="-40" y="-70" width="60" height="70" rx="10" fill="#ffd23a"/><rect x="40" y="-90" width="50" height="90" rx="10" fill="#2fb84a"/>'
             '<circle cx="160" cy="-34" r="34" fill="#ff8a3a"/><rect x="200" y="-60" width="40" height="60" rx="8" fill="#a259ff"/></g>')
    back = (f'{S}<defs>{grad(p + "wall", [(0, "#fff4e0"), (1, "#ffe8c4")])}</defs><rect width="1920" height="900" fill="url(#{p}wall)"/>{tiles}'
            f'<rect x="0" y="620" width="1920" height="30" fill="#c98a5a"/>{window(p, 860, 120, 380, 260)}{clock}{shelf}{fridge}{stove}'
            f'{floor_boards(900, "#e8c08a", "#c89a68")}</svg>')
    return back, f'{S}</svg>'


def animate_kitchen(st, p, t0, t1):
    d = t1 - t0
    st.tw(f"#{p}cm", {"rotation": 360 * d / 15, "svgOrigin": "0 0", "duration": d, "ease": "none"}, t0)
    for k in range(3):
        st.tw(f"#{p}stm{k}", {"y": -60, "opacity": 0, "scaleX": 1.4, "duration": 1.6, "repeat": int(d / 1.6) + 1, "ease": "none"}, t0 + k * 0.5)
    st.tw(f"#{p}wc", {"x": 60, "duration": d, "ease": "none"}, t0)


# ================================================================================ bathroom
@reg("bathroom")
def bathroom(p, v=None):
    tiles = "".join(f'<rect x="{x + 2}" y="{y + 2}" width="76" height="76" rx="6" fill="{"#bfe8ff" if (x // 80 + y // 80) % 2 else "#d8f2ff"}"/>' for x in range(0, 1920, 80) for y in range(0, 880, 80))
    tub = (f'<g transform="translate(1000 700)"><rect x="-520" y="0" width="1040" height="240" rx="120" fill="#fff"/><rect x="-520" y="0" width="1040" height="60" rx="30" fill="#e8f4ff"/>'
           f'<rect x="-440" y="230" width="40" height="60" rx="12" fill="#ffd23a"/><rect x="400" y="230" width="40" height="60" rx="12" fill="#ffd23a"/>'
           f'<g transform="translate(-480 -140)"><rect x="-10" y="0" width="20" height="140" fill="#c8c8d8"/><path d="M-10 0 L60 0 L60 30 L40 30 L40 20 L-10 20z" fill="#c8c8d8"/>'
           f'<circle id="{p}drip" cx="50" cy="40" r="9" fill="#4aa8ff"/></g>'
           + "".join(f'<circle id="{p}fb{k}" cx="{-400 + k * 85}" cy="{-10 - (k % 3) * 18}" r="{36 + (k % 4) * 10}" fill="#fff" opacity="0.92"/>' for k in range(10))
           + f'<g id="{p}duck" transform="translate(260 -40)"><ellipse cx="0" cy="10" rx="56" ry="36" fill="#ffd23a"/><circle cx="34" cy="-26" r="28" fill="#ffd23a"/>'
           f'<path d="M58 -24 L84 -16 L58 -8z" fill="#ff8a00"/><circle cx="40" cy="-32" r="5" fill="#1a1a2a"/></g></g>')
    mirror = ('<g transform="translate(300 260)"><ellipse rx="150" ry="190" fill="#fff"/><ellipse rx="130" ry="170" fill="#bfe6ff"/>'
              '<path d="M-80 -90 L-40 -130 M-60 -40 L20 -120" stroke="#fff" stroke-width="12" stroke-linecap="round" opacity="0.7"/></g>')
    towel = ('<g transform="translate(1680 300)"><rect x="-140" y="0" width="280" height="14" rx="7" fill="#c8c8d8"/>'
             '<rect x="-110" y="10" width="220" height="300" rx="20" fill="#ff7ac6"/><rect x="-110" y="240" width="220" height="24" fill="#fff" opacity="0.7"/></g>')
    bubbles = f'<g>' + "".join(f'<circle id="{p}bb{k}" cx="{random.Random(k).uniform(500, 1500):.0f}" cy="640" r="{8 + k % 4 * 5}" fill="none" stroke="#fff" stroke-width="3" opacity="0.8"/>' for k in range(14)) + "</g>"
    back = (f'{S}<rect width="1920" height="1080" fill="#a8dcf8"/>{tiles}<rect x="0" y="880" width="1920" height="200" fill="#8ac8e8"/>'
            + "".join(f'<rect x="{x}" y="880" width="4" height="200" fill="#6ab0d8"/>' for x in range(0, 1920, 120))
            + f'{mirror}{towel}{bubbles}{tub}</svg>')
    return back, f'{S}</svg>'


def animate_bathroom(st, p, t0, t1):
    d = t1 - t0
    st.tw(f"#{p}duck", {"y": -14, "rotation": 6, "duration": 0.9, "yoyo": True, "repeat": int(d / 0.9), "ease": "sine.inOut"}, t0)
    st.tw(f"#{p}drip", {"y": 120, "opacity": 0, "duration": 0.9, "repeat": int(d / 0.9), "ease": "power2.in"}, t0)
    for k in range(10):
        st.tw(f"#{p}fb{k}", {"scale": 1.1, "transformOrigin": "50% 50%", "duration": 0.7 + k % 3 * 0.2, "yoyo": True, "repeat": int(d / 0.7), "ease": "sine.inOut"}, t0 + k * 0.1)
    for k in range(14):
        st.tw(f"#{p}bb{k}", {"y": -620, "x": 40 if k % 2 else -40, "opacity": 0, "duration": 3 + k % 4 * 0.5, "repeat": int(d / 3) + 1, "ease": "none"}, t0 + k * 0.3)


# ================================================================================ bedroom (day / night)
@reg("bedroom", ["day", "night"])
def bedroom(p, v="day"):
    night = v == "night"
    wall = ("#3a3a7a", "#2a2a5a") if night else ("#e8e0ff", "#d8ccff")
    dots = "".join(f'<path d="M{x} {y} l5 12 13 2 -10 8 3 13 -11 -7 -11 7 3 -13 -10 -8 13 -2z" fill="#fff" opacity="{0.25 if night else 0.35}"/>' for x in range(60, 1920, 150) for y in range(80 + (x // 150 % 2) * 60, 800, 150))
    bed = ('<g transform="translate(1250 640)"><rect x="-380" y="-200" width="40" height="440" rx="16" fill="#c98a5a"/><rect x="340" y="-80" width="40" height="320" rx="16" fill="#c98a5a"/>'
           '<rect x="-360" y="60" width="720" height="140" rx="30" fill="#fff"/><path d="M-360 60 L360 60 L360 200 L-360 200z" fill="#7ab8ff"/>'
           + "".join(f'<rect x="{x}" y="60" width="40" height="140" fill="#fff" opacity="0.4"/>' for x in range(-320, 360, 90)) +
           '<ellipse cx="-240" cy="40" rx="110" ry="50" fill="#fff"/></g>')
    lamp = (f'<g transform="translate(560 640)"><rect x="-80" y="0" width="160" height="200" rx="14" fill="#c98a5a"/>'
            f'<rect x="-8" y="-120" width="16" height="120" fill="#8a5a3a"/><path d="M-70 -120 L70 -120 L46 -210 L-46 -210z" fill="#ffd27a"/>'
            + (f'<circle id="{p}glow" cx="0" cy="-160" r="240" fill="#ffe8a0" opacity="0.25"/>' if night else "") + '</g>')
    toys = ('<g transform="translate(300 900)"><circle cx="0" cy="-40" r="60" fill="#c98a3a"/><circle cx="-44" cy="-90" r="24" fill="#c98a3a"/><circle cx="44" cy="-90" r="24" fill="#c98a3a"/>'
            '<circle cx="-18" cy="-50" r="7" fill="#2a1a10"/><circle cx="18" cy="-50" r="7" fill="#2a1a10"/><ellipse cx="0" cy="-26" rx="16" ry="12" fill="#e8c08a"/></g>'
            '<g transform="translate(160 960)"><rect x="-40" y="-40" width="80" height="80" rx="10" fill="#ff5a5f"/></g>')
    r = random.Random(4)
    back = (f'{S}<defs>{grad(p + "wall", [(0, wall[0]), (1, wall[1])])}</defs><rect width="1920" height="860" fill="url(#{p}wall)"/>{dots}'
            f'{window(p, 760, 140, 360, 300, night)}'
            + (f'<g>{stars(p, 30, r, 820)}</g>' if night else "")
            + f'{bed}{lamp}{floor_boards(860, "#b8805a" if night else "#e3b07a", "#8a5a3a" if night else "#c48c58")}{toys}</svg>')
    if night:
        back = back.replace("</svg>", '<rect width="1920" height="1080" fill="#1a1a4a" opacity="0.25"/></svg>')
    return back, f'{S}</svg>'


def animate_bedroom(st, p, t0, t1, night=False):
    d = t1 - t0
    if night:
        twinkle(st, p, 30, t0, t1)
        st.tw(f"#{p}glow", {"opacity": 0.4, "duration": 1.6, "yoyo": True, "repeat": int(d / 1.6), "ease": "sine.inOut"}, t0)
    else:
        st.tw(f"#{p}wc", {"x": 50, "duration": d, "ease": "none"}, t0)


# ================================================================================ playground
@reg("playground")
def playground(p, v=None):
    swings = (f'<g transform="translate(560 380)"><rect x="-240" y="0" width="480" height="20" rx="10" fill="#ff5a5f"/>'
              f'<path d="M-220 10 L-300 520 M220 10 L300 520" stroke="#ff5a5f" stroke-width="22" stroke-linecap="round"/>'
              + "".join(f'<g transform="translate({x} 20)"><g id="{p}sw{k}"><path d="M-40 0 L-40 300 M40 0 L40 300" stroke="#8a8a9a" stroke-width="6"/>'
                        f'<rect x="-56" y="296" width="112" height="22" rx="8" fill="#1f8fff"/></g></g>' for k, x in enumerate((-110, 110))) + '</g>')
    slide = ('<g transform="translate(1400 400)"><rect x="-200" y="0" width="20" height="500" fill="#2fb84a"/><rect x="-80" y="0" width="20" height="500" fill="#2fb84a"/>'
             + "".join(f'<rect x="-200" y="{y}" width="140" height="12" fill="#2fb84a"/>' for y in range(60, 500, 80)) +
             '<rect x="-210" y="-20" width="170" height="30" rx="10" fill="#ffd23a"/><path d="M-60 -10 Q120 200 300 480 L340 470 Q160 190 -40 -30z" fill="#ff8a00"/></g>')
    seesaw = (f'<g transform="translate(960 870)"><path d="M-30 30 L0 -20 L30 30z" fill="#a259ff"/><g id="{p}seesaw"><rect x="-260" y="-34" width="520" height="22" rx="10" fill="#ffd23a"/>'
              f'<rect x="-250" y="-70" width="14" height="40" fill="#5a5a6a"/><rect x="236" y="-70" width="14" height="40" fill="#5a5a6a"/></g></g>')
    sandpit = '<g transform="translate(260 960)"><rect x="-200" y="-40" width="400" height="90" rx="20" fill="#c98a5a"/><ellipse cx="0" cy="-20" rx="180" ry="30" fill="#ffe0a0"/></g>'
    r = random.Random(9)
    trees = "".join(f'<g transform="translate({x} 720)"><rect x="-12" y="-20" width="24" height="120" fill="#8a5a34"/><circle cy="-80" r="80" fill="{c}"/><circle cx="-50" cy="-40" r="50" fill="{c}"/></g>'
                    for x, c in ((120, "#5fbf4a"), (1780, "#4fae3c"), (1000, "#6ac856")))
    back = (f'{S}<defs>{grad(p + "sky", [(0, "#62bfff"), (1, "#dff4ff")])}{grad(p + "gr", [(0, "#9ad860"), (1, "#62b23a")])}</defs>'
            f'<rect width="1920" height="1080" fill="url(#{p}sky)"/>{sun(p + "sun", 1720, 140, 80)}{cloud(p + "c1", 300, 140, 0.9)}{cloud(p + "c2", 1000, 90, 0.7)}'
            f'<path d="M0 700 Q480 620 960 680 Q1440 620 1920 690 L1920 1080 L0 1080z" fill="#b5e48a"/>{trees}'
            f'<path d="M0 820 Q960 790 1920 820 L1920 1080 L0 1080z" fill="url(#{p}gr)"/>{swings}{slide}{sandpit}{seesaw}</svg>')
    return back, f'{S}</svg>'


def animate_playground(st, p, t0, t1):
    d = t1 - t0
    for k in range(2):
        st.tw(f"#{p}sw{k}", {"rotation": 22 if k == 0 else -22, "svgOrigin": "0 0", "duration": 1.1, "yoyo": True, "repeat": int(d / 1.1), "ease": "sine.inOut"}, t0 + k * 0.4)
    st.tw(f"#{p}seesaw", {"rotation": 10, "svgOrigin": "0 -20", "duration": 1.3, "yoyo": True, "repeat": int(d / 1.3), "ease": "sine.inOut"}, t0)
    st.tw(f"#{p}sunR", {"rotation": 90, "svgOrigin": "0 0", "duration": d, "ease": "none"}, t0)
    st.tw(f"#{p}c1", {"x": 140, "duration": d, "ease": "none"}, t0)
    st.tw(f"#{p}c2", {"x": -120, "duration": d, "ease": "none"}, t0)


# ================================================================================ forest (seasons)
@reg("forest", ["summer", "autumn", "winter"])
def forest(p, v="summer"):
    pal = {"summer": ("#7ec8ff", "#dff4ff", ["#4fae3c", "#5fbf4a", "#3f9a32"], "#7ac04a"),
           "autumn": ("#ffc98a", "#ffecd0", ["#ff8a3a", "#e8642a", "#ffb43a"], "#c8a050"),
           "winter": ("#a8c8e8", "#eef6ff", ["#e8f2ff", "#ffffff", "#d8e8f8"], "#f4f8ff")}[v or "summer"]
    r = random.Random(13)
    trees = ""
    for k, (x, s) in enumerate(((150, 1.2), (420, 0.9), (700, 1.1), (1240, 1.0), (1520, 1.25), (1780, 0.95))):
        c = pal[2][k % 3]
        trees += (f'<g transform="translate({x} 860) scale({s})"><rect x="-26" y="-380" width="52" height="400" rx="16" fill="#8a5a34"/>'
                  f'<g id="{p}tt{k}"><circle cy="-460" r="160" fill="{c}"/><circle cx="-110" cy="-380" r="110" fill="{c}"/><circle cx="110" cy="-390" r="120" fill="{c}"/>'
                  f'<circle cx="-40" cy="-560" r="100" fill="{c}"/>'
                  + ('<circle cx="40" cy="-420" r="40" fill="#fff" opacity="0.5"/>' if v == "winter" else "") + '</g></g>')
    mush = "" if v == "winter" else ('<g transform="translate(980 950)"><rect x="-14" y="-40" width="28" height="44" rx="10" fill="#fff4e0"/><path d="M-50 -36 Q0 -100 50 -36z" fill="#ff3b3b"/>'
                                     '<circle cx="-16" cy="-56" r="8" fill="#fff"/><circle cx="16" cy="-62" r="7" fill="#fff"/></g>')
    fall = ""
    if v in ("autumn", "winter"):
        col = ["#ff8a3a", "#ffb43a", "#e8642a"] if v == "autumn" else ["#fff"]
        fall = "".join((f'<path id="{p}lf{k}" d="M0 0 Q12 -16 24 0 Q12 16 0 0z" fill="{col[k % len(col)]}" transform="translate({r.uniform(0, 1920):.0f} -40)"/>' if v == "autumn"
                        else f'<circle id="{p}lf{k}" cx="{r.uniform(0, 1920):.0f}" cy="-30" r="{r.uniform(4, 9):.1f}" fill="#fff"/>') for k in range(40))
    back = (f'{S}<defs>{grad(p + "sky", [(0, pal[0]), (1, pal[1])])}</defs><rect width="1920" height="1080" fill="url(#{p}sky)"/>'
            f'{cloud(p + "c1", 300, 120, 0.8, "#fff" if v != "winter" else "#f4f8ff")}{cloud(p + "c2", 1500, 150, 0.7)}'
            f'<path d="M0 760 Q480 700 960 750 Q1440 690 1920 750 L1920 1080 L0 1080z" fill="{pal[3]}" opacity="0.7"/>{trees}'
            f'<path d="M0 860 Q960 830 1920 860 L1920 1080 L0 1080z" fill="{pal[3]}"/>'
            f'<path d="M820 1080 Q900 960 980 880 L1060 880 Q1060 980 1140 1080z" fill="{"#d8c8a8" if v != "winter" else "#e0eaf8"}"/>{mush}</svg>')
    return back, f'{S}{fall}</svg>'


def animate_forest(st, p, t0, t1, v="summer"):
    d = t1 - t0
    for k in range(6):
        st.tw(f"#{p}tt{k}", {"rotation": 1.5 if k % 2 else -1.5, "svgOrigin": "0 -380", "duration": 2.4 + k * 0.2, "yoyo": True, "repeat": int(d / 2.4), "ease": "sine.inOut"}, t0)
    if v in ("autumn", "winter"):
        for k in range(40):
            dur = 4 + (k % 5) * 0.8
            st.tw(f"#{p}lf{k}", {"y": 1180, "x": 120 if k % 2 else -120, "rotation": 360 if v == "autumn" else 0, "duration": dur, "repeat": int(d / dur) + 1, "ease": "none"},
                  t0 + (k % 10) * 0.45 - 4)


# ================================================================================ snowy hill
@reg("snow")
def snow(p, v=None):
    r = random.Random(17)
    pines = "".join(f'<g transform="translate({x} {y}) scale({s})"><rect x="-10" y="-10" width="20" height="40" fill="#8a5a34"/>'
                    f'<path d="M0 -220 L90 -10 L-90 -10z" fill="#2a8a5a"/><path d="M0 -220 L60 -80 L-60 -80z" fill="#3aa06a"/><path d="M0 -220 L30 -150 L-30 -150z" fill="#fff"/></g>'
                    for x, y, s in ((140, 760, 1.2), (330, 720, 0.9), (1640, 740, 1.1), (1820, 780, 1.3)))
    snowman = ('<g transform="translate(1300 860)"><circle cy="0" r="110" fill="#fff"/><circle cy="-150" r="80" fill="#fff"/><circle cy="-260" r="60" fill="#fff"/>'
               '<path d="M0 -258 L60 -250 L0 -242z" fill="#ff8a00"/><circle cx="-20" cy="-276" r="7" fill="#1a1a2a"/><circle cx="20" cy="-276" r="7" fill="#1a1a2a"/>'
               '<rect x="-50" y="-340" width="100" height="20" fill="#1a1a2a"/><rect x="-34" y="-400" width="68" height="64" fill="#1a1a2a"/>'
               '<path d="M-70 -200 Q0 -170 70 -200 L80 -180 Q0 -150 -80 -180z" fill="#ff3b3b"/><path d="M-80 -150 L-180 -220 M80 -150 L170 -230" stroke="#8a5a34" stroke-width="10" stroke-linecap="round"/>'
               '<circle cy="-150" r="8" fill="#1a1a2a"/><circle cy="-120" r="8" fill="#1a1a2a"/></g>')
    flakes = "".join(f'<circle id="{p}sf{k}" cx="{r.uniform(0, 1920):.0f}" cy="-20" r="{r.uniform(4, 10):.1f}" fill="#fff"/>' for k in range(60))
    back = (f'{S}<defs>{grad(p + "sky", [(0, "#8ab8e8"), (1, "#e8f2ff")])}</defs><rect width="1920" height="1080" fill="url(#{p}sky)"/>'
            f'{cloud(p + "c1", 400, 140, 1.0, "#f4f8ff", "#d8e4f4")}{cloud(p + "c2", 1400, 100, 0.8, "#f4f8ff", "#d8e4f4")}'
            f'<path d="M0 640 Q500 460 1000 600 Q1400 500 1920 620 L1920 1080 L0 1080z" fill="#e8f0fc"/>{pines}'
            f'<path d="M0 800 Q960 740 1920 800 L1920 1080 L0 1080z" fill="#fff"/><path d="M200 1080 Q700 860 1600 800" stroke="#d8e4f4" stroke-width="30" fill="none" opacity="0.6"/>'
            f'{snowman}</svg>')
    return back, f'{S}{flakes}</svg>'


def animate_snow(st, p, t0, t1):
    d = t1 - t0
    for k in range(60):
        dur = 5 + (k % 6) * 0.7
        st.tw(f"#{p}sf{k}", {"y": 1150, "x": 80 if k % 2 else -80, "duration": dur, "repeat": int(d / dur) + 1, "ease": "none"}, t0 + (k % 12) * 0.4 - 5)
    st.tw(f"#{p}c1", {"x": 100, "duration": d, "ease": "none"}, t0)


# ================================================================================ jungle
@reg("jungle")
def jungle(p, v=None):
    leaf = lambda x, y, s, rot, c: (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><path d="M0 0 Q120 -80 260 0 Q120 80 0 0z" fill="{c}"/>'
                                    f'<path d="M0 0 L250 0" stroke="#1d6a2a" stroke-width="5"/></g>')
    water = (f'<g transform="translate(1500 200)"><path d="M-160 0 Q-150 -40 -100 -40 L100 -40 Q150 -40 160 0 L120 640 L-120 640z" fill="#7a6a5a"/>'
             f'<rect x="-80" y="-30" width="160" height="680" fill="#6ad0ff"/>'
             + "".join(f'<rect id="{p}wf{k}" x="{-60 + k * 30}" y="-30" width="10" height="120" rx="5" fill="#fff" opacity="0.7"/>' for k in range(5)) +
             '<ellipse cx="0" cy="660" rx="220" ry="50" fill="#6ad0ff"/><ellipse cx="0" cy="650" rx="160" ry="30" fill="#fff" opacity="0.5"/></g>')
    vines = "".join(f'<g transform="translate({x} 0)"><g id="{p}vn{k}"><path d="M0 0 Q30 200 0 400 Q-30 520 0 620" stroke="#3f8a32" stroke-width="12" fill="none"/>'
                    + "".join(f'<ellipse cx="{(-1) ** j * 18}" cy="{100 + j * 120}" rx="22" ry="12" fill="#4fae3c"/>' for j in range(4)) + '</g></g>'
                    for k, x in enumerate((300, 760, 1150)))
    parrot = (f'<g id="{p}parrot" transform="translate(-200 260)"><ellipse cx="0" cy="0" rx="60" ry="34" fill="#ff3b3b"/><circle cx="54" cy="-18" r="26" fill="#ff3b3b"/>'
              f'<path d="M74 -18 Q100 -10 80 6z" fill="#ffd23a"/><circle cx="60" cy="-24" r="6" fill="#fff"/><circle cx="62" cy="-24" r="3" fill="#1a1a2a"/>'
              f'<g id="{p}pw"><path d="M-10 -10 Q-40 -90 40 -60z" fill="#1f8fff"/></g><path d="M-56 4 L-130 30 L-120 -4z" fill="#ffd23a"/></g>')
    flowers = "".join(f'<g transform="translate({x} {y})"><g id="{p}hb{k}">' + "".join(
        f'<ellipse cx="{22 * math.cos(a):.0f}" cy="{22 * math.sin(a):.0f}" rx="22" ry="14" fill="{c}" transform="rotate({math.degrees(a):.0f} {22 * math.cos(a):.0f} {22 * math.sin(a):.0f})"/>'
        for a in (0, 1.26, 2.51, 3.77, 5.03)) + '<circle r="10" fill="#ffd23a"/></g></g>'
        for k, (x, y, c) in enumerate(((240, 850, "#ff3b6a"), (620, 900, "#ff8a00"), (1240, 880, "#ff5ac8"), (1780, 860, "#ff3b6a"), (980, 930, "#ffd23a"))))
    bush = "".join(f'<g transform="translate({x} 880)"><circle r="110" fill="{c}"/><circle cx="-90" cy="20" r="80" fill="{c}"/><circle cx="90" cy="20" r="80" fill="{c}"/></g>'
                   for x, c in ((380, "#3aa04a"), (1100, "#45b050"), (1780, "#3aa04a")))
    back = (f'{S}<defs>{grad(p + "sky", [(0, "#7ad0ff"), (0.6, "#b8f0d0"), (1, "#e8fff0")])}</defs><rect width="1920" height="1080" fill="url(#{p}sky)"/>'
            f'{cloud(p + "c1", 500, 120, 0.8)}<path d="M0 640 Q300 500 640 600 Q980 480 1320 590 Q1640 520 1920 580 L1920 1080 L0 1080z" fill="#5ac86a" opacity="0.6"/>'
            f'{water}{bush}<path d="M0 760 Q480 700 960 740 Q1440 700 1920 740 L1920 1080 L0 1080z" fill="#4a9a3a"/>{vines}'
            + leaf(-40, 980, 1.6, -30, "#2f8a32") + leaf(1960, 1000, 1.7, 210, "#3a9a3a") + leaf(-40, 200, 1.4, 20, "#2a7a2a") + leaf(1960, 160, 1.5, 160, "#2f8a32")
            + f'<path d="M0 880 Q960 850 1920 880 L1920 1080 L0 1080z" fill="#3a8a2a"/>{flowers}{parrot}</svg>')
    return back, f'{S}' + leaf(-60, 1080, 2.0, -50, "#257a2a") + leaf(1980, 1080, 2.1, 230, "#2a8a2e") + '</svg>'


def animate_jungle(st, p, t0, t1):
    d = t1 - t0
    for k in range(3):
        st.tw(f"#{p}vn{k}", {"rotation": 6 if k % 2 else -6, "svgOrigin": "0 0", "duration": 2.0 + k * 0.3, "yoyo": True, "repeat": int(d / 2), "ease": "sine.inOut"}, t0)
    for k in range(5):
        st.tw(f"#{p}wf{k}", {"y": 560, "duration": 0.8, "repeat": int(d / 0.8) + 1, "ease": "none"}, t0 + k * 0.15)
    st.tw(f"#{p}parrot", {"x": 2300, "y": 80, "duration": 6.0, "repeat": int(d / 8), "repeatDelay": 2, "ease": "sine.inOut"}, t0 + 1)
    for k in range(5):
        st.tw(f"#{p}hb{k}", {"rotation": 360, "transformOrigin": "50% 50%", "duration": 8 + k, "repeat": int(d / 8), "ease": "none"}, t0)
    st.tw(f"#{p}c1", {"x": 120, "duration": d, "ease": "none"}, t0)
    st.tw(f"#{p}pw", {"scaleY": -0.6, "svgOrigin": "0 -10", "duration": 0.18, "yoyo": True, "repeat": int(d / 0.18), "ease": "sine.inOut"}, t0)


# ================================================================================ outer space
@reg("space")
def space(p, v=None):
    r = random.Random(23)
    planets = (f'<g transform="translate(360 280)"><g id="{p}pl1"><circle r="120" fill="#ff8a5a"/><path d="M-120 -10 Q0 30 120 -10" stroke="#ffb08a" stroke-width="20" fill="none"/>'
               f'<path d="M-110 50 Q0 80 110 50" stroke="#e8643a" stroke-width="16" fill="none"/></g><ellipse rx="200" ry="40" fill="none" stroke="#ffd27a" stroke-width="12" opacity="0.8"/></g>'
               f'<g transform="translate(1600 760)"><g id="{p}pl2"><circle r="160" fill="#7a8aff"/><circle cx="-50" cy="-40" r="30" fill="#5a6ae8"/><circle cx="60" cy="40" r="22" fill="#5a6ae8"/>'
               f'<circle cx="20" cy="-90" r="16" fill="#5a6ae8"/></g></g>'
               f'<g transform="translate(1500 220)"><circle r="56" fill="#ffe27a"/><circle cx="20" cy="-14" r="10" fill="#e8c05a"/></g>')
    rocket = (f'<g id="{p}rocket" transform="translate(860 560) rotate(30)"><path d="M0 -180 Q70 -100 60 60 L-60 60 Q-70 -100 0 -180z" fill="#fff"/>'
              f'<circle cy="-60" r="34" fill="#4aa8ff" stroke="#c8c8d8" stroke-width="8"/><path d="M-60 0 L-110 90 L-60 70z M60 0 L110 90 L60 70z" fill="#ff3b3b"/>'
              f'<g id="{p}flame"><path d="M-40 66 Q0 220 40 66z" fill="#ffb400"/><path d="M-22 66 Q0 160 22 66z" fill="#fff6a0"/></g></g>')
    shoot = "".join(f'<path id="{p}ss{k}" d="M0 0 L-160 60" stroke="#fff" stroke-width="5" stroke-linecap="round" transform="translate({1900 + k * 300} {60 + k * 120})" opacity="0"/>' for k in range(3))
    back = (f'{S}<defs>{grad(p + "sky", [(0, "#0a0a2a"), (0.6, "#1a1a5a"), (1, "#3a2a7a")])}</defs><rect width="1920" height="1080" fill="url(#{p}sky)"/>'
            f'{stars(p, 90, r, 1080)}{shoot}{planets}{rocket}</svg>')
    return back, f'{S}</svg>'


def animate_space(st, p, t0, t1):
    d = t1 - t0
    twinkle(st, p, 90, t0, t1)
    st.tw(f"#{p}pl1", {"rotation": 40, "svgOrigin": "0 0", "duration": d, "ease": "none"}, t0)
    st.tw(f"#{p}pl2", {"rotation": -30, "svgOrigin": "0 0", "duration": d, "ease": "none"}, t0)
    st.tw(f"#{p}rocket", {"y": -30, "x": 20, "duration": 1.2, "yoyo": True, "repeat": int(d / 1.2), "ease": "sine.inOut"}, t0)
    st.tw(f"#{p}flame", {"scaleY": 1.3, "svgOrigin": "0 66", "duration": 0.12, "yoyo": True, "repeat": int(d / 0.12), "ease": "sine.inOut"}, t0)
    for k in range(3):
        st.set(f"#{p}ss{k}", {"opacity": 1}, t0 + 1 + k * 2.5)
        st.tw(f"#{p}ss{k}", {"x": -900, "y": 340, "opacity": 0, "duration": 1.0, "repeat": int(d / 7), "repeatDelay": 6, "ease": "power1.in"}, t0 + 1 + k * 2.5)


# ================================================================================ city street (day / night)
@reg("city", ["day", "night"])
def city(p, v="day"):
    night = v == "night"
    blds = ""
    cols = ["#ff9a8a", "#ffd27a", "#9ad0ff", "#c8a8ff", "#a8e0b0", "#ffb8d8"]
    k = 0
    for j, (x, w, h) in enumerate(((0, 260, 520), (270, 220, 640), (500, 300, 460), (810, 240, 700), (1060, 280, 540), (1350, 230, 620), (1590, 330, 500))):
        y = 820 - h
        c = cols[j % 6] if not night else "#3a3a6a"
        blds += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
        for wy in range(y + 40, 780, 90):
            for wx in range(x + 30, x + w - 50, 70):
                blds += f'<rect id="{p}w{k}" x="{wx}" y="{wy}" width="40" height="50" rx="6" fill="{"#fff3c0" if night else "#e8f6ff"}" opacity="{0.25 if night else 1}"/>'
                k += 1
    nwin = k
    sky = grad(p + "sky", [(0, "#14194a"), (1, "#4a3a9a")]) if night else grad(p + "sky", [(0, "#6cc2ff"), (1, "#dff4ff")])
    bus = (f'<g id="{p}bus" transform="translate(-700 0)"><rect x="0" y="720" width="620" height="200" rx="30" fill="#ffc81e"/>'
           + "".join(f'<rect x="{40 + i * 120}" y="750" width="90" height="70" rx="10" fill="#bfe6ff"/>' for i in range(5)) +
           '<rect x="0" y="850" width="620" height="16" fill="#e8a81e"/>'
           + "".join(f'<g transform="translate({x} 930)"><circle r="42" fill="#2a2a3a"/><circle r="18" fill="#c8c8d8"/></g>' for x in (120, 500)) +
           '<rect x="590" y="790" width="24" height="30" rx="6" fill="#fff6a0"/></g>')
    light = (f'<g transform="translate(1760 560)"><rect x="-8" y="0" width="16" height="360" fill="#3a3a4a"/><rect x="-40" y="-170" width="80" height="180" rx="16" fill="#2a2a3a"/>'
             f'<circle id="{p}lr" cy="-130" r="24" fill="#ff3b3b"/><circle id="{p}ly" cy="-80" r="24" fill="#5a4a1a"/><circle id="{p}lg" cy="-30" r="24" fill="#1a4a2a"/></g>')
    back = (f'{S}<defs>{sky}</defs><rect width="1920" height="1080" fill="url(#{p}sky)"/>'
            + (f'{stars(p, 30, random.Random(5), 300)}<circle cx="1600" cy="140" r="60" fill="#fff6d0"/>' if night else f'{sun(p + "sun", 1700, 130, 70)}{cloud(p + "c1", 300, 120, 0.8)}')
            + f'{blds}<rect x="0" y="820" width="1920" height="40" fill="#c8c0b8"/><rect x="0" y="860" width="1920" height="220" fill="{"#2a2a3a" if night else "#6a6a7a"}"/>'
            + "".join(f'<rect x="{x}" y="960" width="110" height="12" rx="6" fill="#fff"/>' for x in range(0, 1920, 220)) + f'{bus}{light}</svg>')
    return back, f'{S}</svg>', nwin


def animate_city(st, p, t0, t1, nwin=0, night=False):
    d = t1 - t0
    st.tw(f"#{p}bus", {"x": 2700, "duration": 6, "repeat": int(d / 9), "repeatDelay": 3, "ease": "none"}, t0 + 1)
    for k, c in enumerate(("r", "y", "g")):
        on = {"r": "#ff3b3b", "y": "#ffd23a", "g": "#2fe85a"}[c]
        off = {"r": "#5a1a1a", "y": "#5a4a1a", "g": "#1a4a2a"}[c]
        st.tw(f"#{p}l{c}", {"attr": {"fill": on}, "duration": 0.1, "repeat": int(d / 4.5), "repeatDelay": 4.4, "yoyo": False}, t0 + k * 1.5) if False else None
    for t in range(int(d / 4.5) + 1):
        for k, (c, on) in enumerate((("r", "#ff3b3b"), ("y", "#ffd23a"), ("g", "#2fe85a"))):
            tt = t0 + t * 4.5 + k * 1.5
            if tt < t1:
                st.set(f"#{p}lr", {"attr": {"fill": "#ff3b3b" if c == "r" else "#5a1a1a"}}, tt)
                st.set(f"#{p}ly", {"attr": {"fill": "#ffd23a" if c == "y" else "#5a4a1a"}}, tt)
                st.set(f"#{p}lg", {"attr": {"fill": "#2fe85a" if c == "g" else "#1a4a2a"}}, tt)
    if night:
        rr = random.Random(3)
        for k in range(nwin):
            if rr.random() < 0.6:
                st.tw(f"#{p}w{k}", {"opacity": 1, "duration": 0.2}, t0 + rr.uniform(0, min(d, 6)))
        twinkle(st, p, 30, t0, t1)


# ================================================================================ birthday party
@reg("party")
def party(p, v=None):
    cols = ["#ff3b3b", "#ffbf00", "#2fb84a", "#1f8fff", "#a259ff", "#ff7ac6"]
    balloons = "".join(f'<g transform="translate({x} {y})"><g id="{p}bl{k}"><path d="M0 70 Q-12 140 6 240" stroke="#8a8a9a" stroke-width="3" fill="none"/>'
                       f'<ellipse rx="56" ry="70" fill="{cols[k % 6]}"/><ellipse cx="-18" cy="-24" rx="12" ry="20" fill="#fff" opacity="0.5"/><path d="M-8 68 L8 68 L0 80z" fill="{cols[k % 6]}"/></g></g>'
                       for k, (x, y) in enumerate(((150, 300), (290, 230), (420, 320), (1500, 250), (1640, 320), (1780, 230))))
    bunt = f'<g id="{p}bunt"><path d="M0 50 Q480 140 960 60 Q1440 140 1920 50" fill="none" stroke="#c98a5a" stroke-width="5"/>'
    for i in range(26):
        x = 40 + i * 72
        y = 50 + 70 * math.sin(math.pi * ((x % 960) / 960)) + 6
        bunt += f'<path d="M{x - 26} {y:.0f} L{x + 26} {y:.0f} L{x} {y + 56:.0f}z" fill="{cols[i % 6]}"/>'
    bunt += "</g>"
    cake = (f'<g transform="translate(960 760)"><rect x="-260" y="60" width="520" height="40" rx="10" fill="#fff"/><rect x="-200" y="-60" width="400" height="130" rx="20" fill="#ff9ad0"/>'
            f'<rect x="-150" y="-160" width="300" height="110" rx="18" fill="#fff4f8"/><path d="M-200 -50 Q-160 -20 -120 -50 Q-80 -20 -40 -50 Q0 -20 40 -50 Q80 -20 120 -50 Q160 -20 200 -50" fill="none" stroke="#fff" stroke-width="14"/>'
            + "".join(f'<g transform="translate({x} -160)"><rect x="-8" y="-60" width="16" height="60" rx="4" fill="{cols[k]}"/><g id="{p}fl{k}"><path d="M0 -92 Q14 -70 0 -60 Q-14 -70 0 -92z" fill="#ffb400"/></g></g>'
                      for k, x in enumerate((-90, -30, 30, 90))) + '</g>')
    table = '<g transform="translate(960 860)"><rect x="-480" y="0" width="960" height="30" rx="8" fill="#c98a5a"/><path d="M-470 30 L-440 220 M470 30 L440 220" stroke="#a8743e" stroke-width="20"/><path d="M-480 0 L480 0 L460 80 Q0 120 -460 80z" fill="#bfe6ff"/></div></g>'.replace("</div>", "")
    gifts = ('<g transform="translate(300 960)"><rect x="-70" y="-110" width="140" height="110" rx="8" fill="#1f8fff"/><rect x="-12" y="-110" width="24" height="110" fill="#ffd23a"/>'
             '<path d="M0 -110 Q-40 -150 -50 -120 Q-30 -100 0 -110 Q30 -100 50 -120 Q40 -150 0 -110z" fill="#ffd23a"/></g>'
             '<g transform="translate(1640 970)"><rect x="-90" y="-90" width="180" height="90" rx="8" fill="#2fb84a"/><rect x="-12" y="-90" width="24" height="90" fill="#ff3b3b"/></g>')
    back = (f'{S}<defs>{grad(p + "wall", [(0, "#fff0f8"), (1, "#ffe0f0")])}</defs><rect width="1920" height="900" fill="url(#{p}wall)"/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="10" fill="{cols[(x + y) % 6]}" opacity="0.35"/>' for x in range(60, 1920, 140) for y in range(200, 860, 140))
            + f'{bunt}<g transform="translate(960 220)"><rect x="-300" y="-50" width="600" height="100" rx="50" fill="#fff"/>'
            f'<text x="0" y="22" text-anchor="middle" font-family="Rounded,sans-serif" font-weight="700" font-size="64" fill="#ff5a8a">HAPPY BIRTHDAY!</text></g>'
            f'{balloons}{floor_boards(900, "#e8c08a", "#c89a68")}{table}{cake}{gifts}</svg>')
    return back, f'{S}</svg>'


def animate_party(st, p, t0, t1):
    d = t1 - t0
    for k in range(6):
        st.tw(f"#{p}bl{k}", {"y": -24, "rotation": 5 if k % 2 else -5, "duration": 1.4 + k * 0.15, "yoyo": True, "repeat": int(d / 1.4), "ease": "sine.inOut"}, t0 + k * 0.2)
    for k in range(4):
        st.tw(f"#{p}fl{k}", {"scaleY": 1.3, "scaleX": 0.8, "svgOrigin": "0 -60", "duration": 0.14, "yoyo": True, "repeat": int(d / 0.14), "ease": "sine.inOut"}, t0 + k * 0.05)
    st.tw(f"#{p}bunt", {"y": 6, "duration": 1.2, "yoyo": True, "repeat": int(d / 1.2), "ease": "sine.inOut"}, t0)


# ================================================================================ farmyard
@reg("farmyard")
def farmyard(p, v=None):
    barn = ('<g transform="translate(1360 380)"><rect x="0" y="120" width="440" height="420" fill="#e8322c"/><path d="M-30 130 L220 -40 L470 130z" fill="#b8221c"/>'
            '<rect x="150" y="300" width="140" height="240" fill="#fff"/><path d="M150 300 L290 540 M290 300 L150 540" stroke="#e8322c" stroke-width="14"/>'
            '<rect x="180" y="160" width="80" height="80" fill="#fff"/><rect x="190" y="170" width="60" height="60" fill="#ffd27a"/></g>')
    mill = (f'<g transform="translate(320 560)"><path d="M-30 0 L-18 -260 L18 -260 L30 0z" fill="#fff4e4"/>'
            f'<g transform="translate(0 -250)"><g id="{p}mill">' + "".join(f'<rect x="-8" y="-150" width="16" height="150" rx="4" fill="#c98a5a" transform="rotate({a})"/>' for a in (0, 90, 180, 270))
            + '<circle r="14" fill="#5a3a2a"/></g></g></g>')
    hay = "".join(f'<g transform="translate({x} 900)"><rect x="-90" y="-80" width="180" height="90" rx="20" fill="#f2c84a"/>'
                  f'<path d="M-70 -60 L70 -60 M-70 -30 L70 -30" stroke="#d8a830" stroke-width="5"/></g>' for x in (900, 1100))
    fence = "".join(f'<rect x="{x}" y="800" width="20" height="120" fill="#fff4e4"/>' for x in range(0, 760, 70)) + '<rect x="0" y="820" width="760" height="16" fill="#fff4e4"/><rect x="0" y="870" width="760" height="16" fill="#fff4e4"/>'
    tractor = (f'<g id="{p}tractor" transform="translate(-500 0)"><rect x="0" y="820" width="260" height="110" rx="16" fill="#2fb84a"/><rect x="150" y="720" width="110" height="110" rx="10" fill="#2fb84a"/>'
               f'<rect x="166" y="736" width="78" height="60" rx="6" fill="#bfe6ff"/><rect x="40" y="770" width="20" height="60" fill="#5a5a6a"/>'
               f'<g transform="translate(70 940)"><circle r="48" fill="#2a2a3a"/><circle r="20" fill="#ffd23a"/></g><g transform="translate(210 920)"><circle r="70" fill="#2a2a3a"/><circle r="30" fill="#ffd23a"/></g></g>')
    hens = "".join(f'<g transform="translate({x} 990)"><g id="{p}hen{k}"><ellipse cx="0" cy="0" rx="34" ry="26" fill="#fff"/><circle cx="26" cy="-24" r="16" fill="#fff"/>'
                   f'<path d="M40 -24 L54 -20 L40 -16z" fill="#ffb400"/><path d="M18 -40 q4 -12 10 0 q4 -12 10 0" fill="#ff3b3b"/><circle cx="30" cy="-28" r="3" fill="#1a1a2a"/></g></g>'
                   for k, x in enumerate((560, 700)))
    back = (f'{S}<defs>{grad(p + "sky", [(0, "#62bfff"), (1, "#e0f4ff")])}{grad(p + "gr", [(0, "#a8dc60"), (1, "#6ab83a")])}</defs>'
            f'<rect width="1920" height="1080" fill="url(#{p}sky)"/>{sun(p + "sun", 1720, 140, 80)}{cloud(p + "c1", 700, 120, 0.9)}'
            f'<path d="M0 700 Q480 600 960 680 Q1440 600 1920 690 L1920 1080 L0 1080z" fill="#b8e48a"/>{mill}{barn}'
            f'<path d="M0 860 Q960 830 1920 860 L1920 1080 L0 1080z" fill="url(#{p}gr)"/>{fence}{hay}{hens}{tractor}</svg>')
    return back, f'{S}</svg>'


def animate_farmyard(st, p, t0, t1):
    d = t1 - t0
    st.tw(f"#{p}mill", {"rotation": 360 * d / 6, "svgOrigin": "0 0", "duration": d, "ease": "none"}, t0)
    st.tw(f"#{p}tractor", {"x": 2600, "duration": 9, "repeat": int(d / 12), "repeatDelay": 3, "ease": "none"}, t0 + 0.5)
    for k in range(2):
        st.tw(f"#{p}hen{k}", {"rotation": 25, "svgOrigin": "20 0", "duration": 0.2, "yoyo": True, "repeat": int(d / 0.8), "repeatDelay": 0.4, "ease": "power2.in"}, t0 + k * 0.3)
    st.tw(f"#{p}sunR", {"rotation": 90, "svgOrigin": "0 0", "duration": d, "ease": "none"}, t0)
    st.tw(f"#{p}c1", {"x": 160, "duration": d, "ease": "none"}, t0)


# ================================================================================ rainbow candy land
@reg("rainbowland")
def rainbowland(p, v=None):
    cols = ["#ff3b3b", "#ff8a00", "#ffd23a", "#2fb84a", "#1f8fff", "#a259ff"]
    rb = "".join(f'<path d="M160 900 A800 700 0 0 1 1760 900" fill="none" stroke="{c}" stroke-width="44" transform="translate(0 {k * 44})" opacity="0.9"/>' for k, c in enumerate(cols))
    lolli = "".join(f'<g transform="translate({x} 900) scale({s})"><rect x="-8" y="-260" width="16" height="260" fill="#fff"/><g transform="translate(0 -300)"><g id="{p}lp{k}">'
                    f'<circle r="80" fill="{c}"/><path d="M0 0 m-60 0 a60 60 0 1 0 120 0 a44 44 0 1 0 -88 0 a28 28 0 1 0 56 0" fill="none" stroke="#fff" stroke-width="10"/></g></g></g>'
                    for k, (x, s, c) in enumerate(((220, 1.1, "#ff7ac6"), (1700, 1.0, "#8ad0ff"), (560, 0.8, "#c8a8ff"), (1400, 0.85, "#ffd27a"))))
    puffs = "".join(cloud(p + f"cc{k}", x, y, s, c, "#ffd8ec") for k, (x, y, s, c) in enumerate(((300, 160, 1.0, "#ffe0f0"), (1000, 100, 0.8, "#e8e0ff"), (1600, 180, 0.9, "#ffe8f8"))))
    spark = "".join(f'<path id="{p}sk{k}" d="M{x} {y} l8 -22 l8 22 l22 8 l-22 8 l-8 22 l-8 -22 l-22 -8z" fill="#fff"/>' for k, (x, y) in enumerate(((400, 400), (900, 300), (1300, 450), (1600, 380), (700, 560), (1150, 220))))
    back = (f'{S}<defs>{grad(p + "sky", [(0, "#c8a8ff"), (0.5, "#ffc8e8"), (1, "#fff0d8")])}</defs><rect width="1920" height="1080" fill="url(#{p}sky)"/>'
            f'{puffs}{rb}{spark}<path d="M0 860 Q480 800 960 850 Q1440 800 1920 850 L1920 1080 L0 1080z" fill="#a8f0c8"/>'
            f'<path d="M0 920 Q960 890 1920 920 L1920 1080 L0 1080z" fill="#7ae0a8"/>{lolli}</svg>')
    return back, f'{S}</svg>'


def animate_rainbowland(st, p, t0, t1):
    d = t1 - t0
    for k in range(4):
        st.tw(f"#{p}lp{k}", {"rotation": 360, "svgOrigin": "0 0", "duration": 6 + k, "repeat": int(d / 6), "ease": "none"}, t0)
    for k in range(6):
        st.tw(f"#{p}sk{k}", {"scale": 0.2, "opacity": 0.3, "transformOrigin": "50% 50%", "duration": 0.6, "yoyo": True, "repeat": int(d / 0.6), "ease": "sine.inOut"}, t0 + k * 0.17)
    for k in range(3):
        st.tw(f"#{p}cc{k}", {"x": 80 if k % 2 else -80, "duration": 3, "yoyo": True, "repeat": int(d / 3), "ease": "sine.inOut"}, t0)
