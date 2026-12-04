"""Outdoor theme pack for bgkit. Each theme: several times of day, weathers and layouts (odd layouts are mirrored).

    farm        red barn, silo, windmill with turning sails, hay bales, chickens pecking, pond with a duck
    meadow      the family house with garden, apple trees, fence, flowers, swing on a tree
"""
import math
import bgkit
from bgkit import mix


# ------------------------------------------------------------------ farm props
def barn(k, x, y, s=1.0):
    red, dk = "#d8423a", "#a82e28"
    win = "#ffd86a" if k.night else "#fff3d8"
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">'
           f'<path d="M-200 0 L-200 -230 L-120 -330 L120 -330 L200 -230 L200 0z" fill="{red}"/>'
           f'<path d="M-220 -222 L-128 -350 L128 -350 L220 -222" fill="none" stroke="#fff" stroke-width="16" stroke-linejoin="round" stroke-linecap="round"/>'
           f'<path d="M-232 -214 L-130 -360 L130 -360 L232 -214 L208 -214 L120 -336 L-120 -336 L-208 -214z" fill="#5a4a5a"/>'
           f'<rect x="-80" y="-170" width="160" height="170" fill="{dk}"/><rect x="-80" y="-170" width="160" height="170" fill="none" stroke="#fff" stroke-width="10"/>'
           f'<path d="M-80 -170 L80 0 M80 -170 L-80 0" stroke="#fff" stroke-width="8"/>'
           f'<rect x="-40" y="-290" width="80" height="60" rx="6" fill="{win}" stroke="#fff" stroke-width="8"/>'
           f'<rect x="-200" y="-12" width="400" height="12" fill="#000" opacity="0.08"/></g>')
    if k.night:
        k.add("lights", f'<circle cx="{x:.0f}" cy="{y - 260 * s:.0f}" r="{70 * s:.0f}" fill="#ffd86a" opacity="0.10"/>'
                        f'<circle cx="{x:.0f}" cy="{y - 260 * s:.0f}" r="{48 * s:.0f}" fill="#ffd86a" opacity="0.12"/>')
    return svg


def silo(k, x, y, s=1.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-60" y="-380" width="120" height="380" fill="#c8ccd8"/>'
            + "".join(f'<rect x="-60" y="{-380 + i * 48}" width="120" height="6" fill="#a8aebc"/>' for i in range(8))
            + '<path d="M-64 -380 Q0 -470 64 -380z" fill="#8a96ac"/><rect x="40" y="-380" width="20" height="380" fill="#000" opacity="0.08"/></g>')


def windmill(k, x, y, s=1.0):
    sid = k.id("wm")
    sails = "".join(f'<g transform="rotate({a})"><rect x="-8" y="-210" width="16" height="200" fill="#8a6a4a"/>'
                    f'<rect x="8" y="-200" width="54" height="170" fill="#fff8ec" stroke="#8a6a4a" stroke-width="4"/>'
                    + "".join(f'<path d="M8 {-200 + j * 34} h54" stroke="#c8b8a0" stroke-width="3"/>' for j in range(1, 5)) + '</g>' for a in (0, 90, 180, 270))
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-70 0 L-44 -330 L44 -330 L70 0z" fill="#f4e6cc"/>'
           f'<path d="M-56 -330 L0 -400 L56 -330z" fill="#c8524a"/><rect x="-22" y="-80" width="44" height="80" rx="22" fill="#8a5a34"/>'
           f'<circle cx="0" cy="-230" r="20" fill="{"#ffd86a" if k.night else "#bfe6ff"}" stroke="#8a6a4a" stroke-width="5"/>'
           f'<g transform="translate(0 -340)"><g id="{sid}">{sails}</g><circle r="16" fill="#6a4a2a"/></g></g>')
    sp = 130 if k.weather == "windy" else 60
    k.anim(lambda st, t0, t1: st.tw(f"#{sid}", {"rotation": sp * (t1 - t0), "svgOrigin": "0 0", "duration": t1 - t0, "ease": "none"}, t0))
    return svg


def haybale(x, y, s=1.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-70" y="-90" width="140" height="90" rx="22" fill="#f2c84a"/>'
            f'<ellipse cx="-70" cy="-45" rx="22" ry="45" fill="#e0b03a"/><path d="M-50 -90 v90 M50 -90 v90" stroke="#c8962a" stroke-width="6"/>'
            + "".join(f'<path d="M{dx} -80 q6 20 0 40" fill="none" stroke="#d8a832" stroke-width="3"/>' for dx in (-20, 0, 20, 34)) + '</g>')


def chicken(k, x, y, s=1.0, col="#ffffff"):
    cid = k.id("ck")
    if k.weather == "snow" and col == "#ffffff":
        col = "#f6d6a0"          # a white hen would vanish on the snow
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><ellipse cx="0" cy="-30" rx="34" ry="28" fill="{col}"/>'
           f'<path d="M-30 -40 Q-52 -70 -34 -60 Q-44 -80 -24 -54z" fill="{col}"/>'
           f'<path d="M-8 0 v-6 M8 0 v-6" stroke="#ff9a2a" stroke-width="4"/>'
           f'<g id="{cid}"><circle cx="24" cy="-62" r="18" fill="{col}"/><path d="M38 -64 l14 4 l-14 5z" fill="#ff9a2a"/>'
           f'<path d="M18 -80 q4 -10 8 0 q4 -10 8 0" fill="#ff3b3b"/><circle cx="28" cy="-66" r="3.5" fill="#222"/>'
           f'<path d="M34 -54 q4 8 -2 10" fill="#ff3b3b"/></g></g>')
    off = k.rnd.uniform(0, 1.5)

    def peck(st, t0, t1):
        t = t0 + off
        while t < t1:
            st.tw(f"#{cid}", {"rotation": 38, "svgOrigin": "10 -40", "duration": 0.16, "yoyo": True, "repeat": 3, "ease": "power1.inOut"}, t)
            t += 2.2
    k.anim(peck)
    return svg


def pond(k, x, y, s=1.0, duck=True):
    did = k.id("dk")
    ice = k.weather == "snow"
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><ellipse cx="0" cy="0" rx="230" ry="60" fill="#5a9a4a"/>'
           f'<ellipse cx="0" cy="0" rx="210" ry="48" fill="{"#d8ecff" if ice else "#5ab8e8"}"/>'
           f'<ellipse cx="-60" cy="-10" rx="90" ry="12" fill="#fff" opacity="0.35"/>'
           + ("" if ice or not duck else
              f'<g id="{did}"><ellipse cx="0" cy="-10" rx="40" ry="22" fill="#ffd23a"/><circle cx="30" cy="-34" r="17" fill="#ffd23a"/>'
              f'<path d="M44 -34 l16 3 l-16 6z" fill="#ff8a1a"/><circle cx="34" cy="-38" r="3" fill="#222"/></g>')
           + "".join(f'<path d="M{rx} -4 v-40" stroke="#4a8a3a" stroke-width="5"/><ellipse cx="{rx}" cy="-50" rx="6" ry="16" fill="#8a5a34"/>' for rx in (-190, -170, 180))
           + '</g>')
    if duck and not ice:
        k.anim(lambda st, t0, t1: st.tw(f"#{did}", {"x": -120, "duration": 3.2, "yoyo": True, "repeat": int((t1 - t0) / 3.2) + 1, "ease": "sine.inOut"}, t0))
    return svg


@bgkit.theme("farm", weathers=("clear", "cloudy", "windy", "rain", "snow"), arrangements=2)
def farm(k):
    X = k.X
    k.sky()
    k.far_hills(690, ["#b8e68a", "#a2d878"] if k.weather != "snow" else ["#e8f0fa", "#dce6f2"])
    k.ground(830, ("#a6e070", "#6cbe44"))
    if k.arr == 0:
        k.add("mid", barn(k, X(300), 830, 1.0))
        k.add("mid", silo(k, X(560), 830, 0.85))
        k.add("mid", windmill(k, X(1650), 840, 1.0))
        k.add("mid", k.fence(800, X(1180) if not k.mirror else 0, 1920 if not k.mirror else X(1180)))
        k.add("props", haybale(X(1450), 920, 0.9) + haybale(X(1600), 950, 1.0))
        k.add("props", chicken(k, X(820), 960, 1.0) + chicken(k, X(1240), 990, 0.9, "#f0c890"))
    else:
        k.add("mid", windmill(k, X(240), 820, 0.9))
        k.add("mid", barn(k, X(1580), 830, 1.05))
        k.add("mid", k.tree(X(1180), 800, 0.8, "apple"))
        k.add("props", pond(k, X(380), 960, 0.9))
        k.add("props", chicken(k, X(1300), 980, 1.0) + chicken(k, X(1420), 940, 0.85, "#c86a3a"))
        k.add("props", haybale(X(1780), 990, 1.0))
    k.add("props", k.bush(X(70), 1090, 1.1))
    k.butterflies(2)
    if k.night:
        k.fireflies(14)


@bgkit.theme("meadow", weathers=("clear", "cloudy", "windy", "rain", "snow"), arrangements=2)
def meadow(k):
    X = k.X
    k.sky()
    k.far_hills(700)
    k.far_trees(760, ("#6abb52", "#58a846")) if k.arr == 1 else None
    k.ground(840, ("#9adc64", "#5fb63e"))
    k.add("mid", k.house(X(1420) if not k.mirror else X(1800), 440, 1.0))
    trees = [(X(180), 860, 1.05, "apple"), (X(1260), 840, 0.7, "round")] if k.arr == 0 else [(X(200), 860, 1.0, "blossom"), (X(560), 830, 0.6, "round")]
    for (x, y, s, kind) in trees:
        k.add("mid", k.tree(x, y, s, kind))
    k.add("mid", k.fence(810, 0, 1380) if not k.mirror else k.fence(810, 540, 1920))
    if k.arr == 0:   # rope swing on the apple tree
        sw = k.id("sw")
        k.add("props", f'<g transform="translate({X(180) + (70 if not k.mirror else -70):.0f} 690)"><g id="{sw}"><path d="M-30 0 L-30 200 M30 0 L30 200" stroke="#8a6a4a" stroke-width="5"/>'
                       f'<rect x="-46" y="196" width="92" height="16" rx="6" fill="#ff6f6f"/></g></g>')
        k.anim(lambda st, t0, t1: st.tw(f"#{sw}", {"rotation": 14, "svgOrigin": "0 0", "duration": 1.4, "yoyo": True, "repeat": int((t1 - t0) / 1.4) + 1, "ease": "sine.inOut"}, t0))
    k.add("props", k.bush(X(1860), 1100, 1.2, berries="#ff4a6a") + k.bush(X(80), 1110, 1.0))
    k.butterflies(3)
    if k.night:
        k.fireflies(18)
