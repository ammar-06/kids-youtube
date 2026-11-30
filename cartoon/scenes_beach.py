"""Backgrounds for the beach-day story. Each returns (back_svg, front_svg) for a 1920x1080 world; every id is
prefixed with `p` so a scene can appear in several shots. animate_<name>(st, p, t0, t1) adds its motion.

  home      sunny living room, window with sunrise, sofa, beach bag
  road      day road: sky, hills + trees that scroll past, dashed road (car drawn by the story)
  beach     wide beach: sea, waves, sparkles, palm tree, umbrella, towel
  castle    sandcastle close-up: low camera on the sand, sea strip behind
  shore     water's edge: big sea, foam line (the big wave is a separate element)
  under     under the sea: light rays, seaweed, rocks, bubbles, fish, crab, octopus
  van       promenade with the ice-cream van
  sunset    orange sunset over the sea, palm silhouettes
  night     night road: stars, moon, dark hills scrolling
"""
import math
import random

S = '<svg width="1920" height="1080" viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;overflow:visible">'


def grad(id_, stops, vertical=True):
    a = 'x1="0" y1="0" x2="0" y2="1"' if vertical else 'x1="0" y1="0" x2="1" y2="0"'
    return f'<linearGradient id="{id_}" {a}>' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + '</linearGradient>'


def cloud(id_, x, y, s, col="#fff", shade="#e6f4ff"):
    return (f'<g transform="translate({x} {y}) scale({s})"><g id="{id_}"><ellipse cx="0" cy="8" rx="120" ry="34" fill="{shade}"/>'
            f'<ellipse cx="0" cy="0" rx="90" ry="40" fill="{col}"/><ellipse cx="-62" cy="12" rx="60" ry="30" fill="{col}"/>'
            f'<ellipse cx="64" cy="10" rx="64" ry="32" fill="{col}"/><ellipse cx="12" cy="-28" rx="56" ry="38" fill="{col}"/></g></g>')


def sun(id_, x, y, r=86, face=True, col=("#fff7b0", "#ffd84a", "#ffb41e")):
    out = (f'<g transform="translate({x} {y})"><g id="{id_}"><radialGradient id="{id_}G"><stop offset="0" stop-color="{col[0]}"/>'
           f'<stop offset="0.6" stop-color="{col[1]}"/><stop offset="1" stop-color="{col[2]}"/></radialGradient>'
           f'<g id="{id_}R">' + "".join(f'<path d="M-9 {-r - 64} L0 {-r - 18} L9 {-r - 64} Q0 {-r - 74} -9 {-r - 64}z" fill="#ffe36a" transform="rotate({a})"/>' for a in range(0, 360, 30))
           + f'</g><circle r="{r}" fill="url(#{id_}G)"/>')
    if face:
        out += (f'<ellipse cx="{-r * 0.33:.0f}" cy="{-r * 0.14:.0f}" rx="8" ry="11" fill="#7a4a12"/><ellipse cx="{r * 0.33:.0f}" cy="{-r * 0.14:.0f}" rx="8" ry="11" fill="#7a4a12"/>'
                f'<path d="M{-r * 0.35:.0f} {r * 0.2:.0f} Q0 {r * 0.52:.0f} {r * 0.35:.0f} {r * 0.2:.0f}" fill="none" stroke="#7a4a12" stroke-width="6" stroke-linecap="round"/>')
    return out + '</g></g>'


def palm(id_, x, y, s=1.0, trunk="#a8743e", leaf="#3fae4a", sil=False):
    tc, lc = ("#5a2a3a", "#5a2a3a") if sil else (trunk, leaf)
    leaves = "".join(f'<path d="M0 0 Q{70 * math.cos(a):.0f} {-40 + 70 * math.sin(a) - 30:.0f} {150 * math.cos(a):.0f} {150 * math.sin(a) + 20:.0f} '
                     f'Q{70 * math.cos(a):.0f} {70 * math.sin(a) - 10:.0f} 0 0z" fill="{lc}"/>' for a in (-2.8, -2.2, -1.6, -1.0, -0.35, 0.3))
    nuts = "" if sil else '<circle cx="-10" cy="12" r="14" fill="#7a4a22"/><circle cx="12" cy="14" r="13" fill="#7a4a22"/>'
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M-14 0 Q-30 -150 -4 -320 L18 -320 Q-4 -150 14 0z" fill="{tc}"/>'
            + "".join(f'<path d="M{-18 + k * 1.5:.0f} {-k * 40} l34 -6" stroke="#8a5a2e" stroke-width="4" opacity="{0 if sil else 0.6}"/>' for k in range(1, 8))
            + f'<g transform="translate(6 -320)"><g id="{id_}">{leaves}{nuts}</g></g></g>')


# ============================================================================== home
def home(p):
    win = (f'<g transform="translate(1080 150)"><rect x="-16" y="-16" width="652" height="452" rx="24" fill="#fff"/>'
           f'<clipPath id="{p}wc"><rect width="620" height="420" rx="14"/></clipPath><g clip-path="url(#{p}wc)">'
           f'<defs>{grad(p + "ws", [(0, "#ffd9a8"), (0.6, "#bfe6ff"), (1, "#8fd3ff")])}</defs><rect width="620" height="420" fill="url(#{p}ws)"/>'
           f'<g id="{p}rise">{sun(p + "sun", 470, 300, 70)}</g>{cloud(p + "c1", 140, 90, 0.6)}{cloud(p + "c2", 400, 150, 0.45)}'
           f'<path d="M0 330 Q160 280 310 320 Q460 270 620 310 L620 420 L0 420z" fill="#8ed36a"/>'
           f'<path d="M0 380 Q300 350 620 375 L620 420 L0 420z" fill="#4aa8e8"/></g>'
           f'<rect x="302" y="0" width="16" height="420" fill="#fff"/><rect x="0" y="202" width="620" height="16" fill="#fff"/>'
           f'<path d="M-60 -40 Q20 160 -20 440 L-110 440 Q-80 160 -110 -40z" fill="#ff9a8a"/><path d="M680 -40 Q600 160 640 440 L730 440 Q700 160 730 -40z" fill="#ff9a8a"/>'
           f'<rect x="-130" y="-58" width="880" height="20" rx="10" fill="#c98a5a"/></g>')
    stripes = "".join(f'<rect x="{x}" y="0" width="60" height="820" fill="#fff" opacity="0.18"/>' for x in range(0, 1920, 120))
    sofa = ('<g transform="translate(330 700)"><rect x="-260" y="-150" width="520" height="150" rx="40" fill="#5a8ad8"/>'
            '<rect x="-300" y="-60" width="600" height="120" rx="34" fill="#6a9ae6"/><rect x="-320" y="-130" width="70" height="190" rx="30" fill="#4a7ac8"/>'
            '<rect x="250" y="-130" width="70" height="190" rx="30" fill="#4a7ac8"/><circle cx="-120" cy="-90" r="46" fill="#ffd23a"/>'
            '<rect x="-280" y="60" width="20" height="40" fill="#8a5a3a"/><rect x="260" y="60" width="20" height="40" fill="#8a5a3a"/></g>')
    frames = ('<g transform="translate(700 260)"><rect x="-80" y="-64" width="160" height="128" rx="10" fill="#fff" stroke="#ff8a00" stroke-width="10"/>'
              '<path d="M-60 40 Q-20 -30 20 20 Q40 -10 62 40z" fill="#4aa8e8"/><circle cx="34" cy="-24" r="16" fill="#ffd23a"/></g>')
    floor = (f'<rect x="0" y="820" width="1920" height="260" fill="#e3b07a"/>'
             + "".join(f'<rect x="0" y="{y}" width="1920" height="3" fill="#c48c58" opacity="0.6"/>' for y in range(850, 1080, 40))
             + '<ellipse cx="1000" cy="960" rx="700" ry="90" fill="#ff8aa8"/><ellipse cx="1000" cy="960" rx="620" ry="70" fill="none" stroke="#fff" stroke-width="8" stroke-dasharray="24 18"/>')
    back = (f'{S}<defs>{grad(p + "wall", [(0, "#fff1c4"), (1, "#ffe2a0")])}</defs><rect width="1920" height="820" fill="url(#{p}wall)"/>{stripes}'
            f'<rect x="0" y="800" width="1920" height="22" fill="#fff"/>{win}{frames}{sofa}{floor}'
            f'<g transform="translate(1820 560)"><rect x="-8" y="0" width="16" height="300" fill="#c98a5a"/><path d="M-70 0 L70 0 L46 -100 L-46 -100z" fill="#ffe27a"/></g></svg>')
    front = f'{S}</svg>'
    return back, front


def animate_home(st, p, t0, t1):
    st.tw(f"#{p}rise", {"y": -120, "duration": t1 - t0, "ease": "sine.out"}, t0)
    st.tw(f"#{p}sunR", {"rotation": 90, "svgOrigin": "0 0", "duration": t1 - t0, "ease": "none"}, t0)
    st.tw(f"#{p}c1", {"x": 60, "duration": t1 - t0, "ease": "none"}, t0)
    st.tw(f"#{p}c2", {"x": -40, "duration": t1 - t0, "ease": "none"}, t0)


# ============================================================================== road (day / night)
def _hills(p, cols, dark=False):
    r = random.Random(7)
    hill = lambda y, c, k: (f'<g id="{p}{k}">' + "".join(
        f'<path d="M{x} 1080 L{x} {y} Q{x + 240} {y - 120} {x + 480} {y} Q{x + 720} {y - 90} {x + 960} {y} L{x + 960} 1080z" fill="{c}"/>'
        for x in range(0, 3840, 960)) + '</g>')
    trees = f'<g id="{p}trees">'
    for k in range(16):
        x = k * 240 + r.uniform(-30, 30)
        s = r.uniform(0.8, 1.2)
        trees += (f'<g transform="translate({x:.0f} 700) scale({s:.2f})"><rect x="-10" y="-20" width="20" height="90" fill="{"#2a2a4a" if dark else "#8a5a34"}"/>'
                  f'<circle cy="-70" r="70" fill="{cols[2]}"/><circle cx="-40" cy="-40" r="44" fill="{cols[3]}"/></g>')
    trees += "</g>"
    return hill(560, cols[0], "far") + hill(640, cols[1], "mid") + trees


def road(p, night=False):
    if night:
        sky = (f'<defs>{grad(p + "sky", [(0, "#14194a"), (0.7, "#3a3a8a"), (1, "#5a4aa0")])}</defs><rect width="1920" height="1080" fill="url(#{p}sky)"/>'
               + "".join(f'<circle id="{p}st{k}" cx="{x}" cy="{y}" r="{r_}" fill="#fff"/>' for k, (x, y, r_) in enumerate(
                   (random.Random(3).uniform(0, 1920), random.Random(k).uniform(20, 480), random.Random(k + 9).uniform(2, 5)) for k in range(60)))
               + f'<g transform="translate(1560 180)"><circle r="80" fill="#fff6d0"/><circle cx="34" cy="-20" r="72" fill="url(#{p}sky)"/></g>')
        hills = _hills(p, ("#2a2a6a", "#22225a", "#1a3a3a", "#163232"), dark=True)
        roadc, line = "#2a2a3a", "#ffe9a0"
    else:
        sky = (f'<defs>{grad(p + "sky", [(0, "#6cc2ff"), (1, "#dff4ff")])}</defs><rect width="1920" height="1080" fill="url(#{p}sky)"/>'
               f'{sun(p + "sun", 1700, 150)}{cloud(p + "c1", 300, 150, 1.0)}{cloud(p + "c2", 900, 90, 0.7)}{cloud(p + "c3", 1350, 200, 0.85)}')
        hills = _hills(p, ("#b5e48a", "#9ad870", "#5fbf4a", "#4fae3c"))
        roadc, line = "#6a6a7a", "#fff"
    dashes = f'<g id="{p}dash">' + "".join(f'<rect x="{x}" y="902" width="120" height="14" rx="7" fill="{line}"/>' for x in range(0, 3840, 240)) + "</g>"
    back = (f'{S}{sky}{hills}<rect x="0" y="790" width="1920" height="290" fill="{roadc}"/>'
            f'<rect x="0" y="790" width="1920" height="16" fill="{"#3a3a4a" if night else "#8a8a9a"}"/>{dashes}'
            f'<rect x="0" y="1040" width="1920" height="40" fill="{"#1e3a2a" if night else "#5fb63e"}"/></svg>')
    return back, f'{S}</svg>'


def animate_road(st, p, t0, t1, speed=1.0, night=False):
    d = t1 - t0
    for k, per in (("far", 14), ("mid", 7), ("trees", 3.2), ("dash", 0.9)):
        per = per / speed
        n = max(1, int(d / per) + 1)
        st.set(f"#{p}{k}", {"x": 0}, t0)
        st.tw(f"#{p}{k}", {"x": -960 if k != "dash" else -240, "duration": per, "repeat": n, "ease": "none"}, t0)
    if night:
        for k in range(0, 60, 3):
            st.tw(f"#{p}st{k}", {"opacity": 0.3, "duration": 0.6 + (k % 5) * 0.2, "yoyo": True, "repeat": int(d / 0.8), "ease": "sine.inOut"}, t0)
    else:
        st.tw(f"#{p}c1", {"x": -200, "duration": d, "ease": "none"}, t0)
        st.tw(f"#{p}c2", {"x": -260, "duration": d, "ease": "none"}, t0)
        st.tw(f"#{p}c3", {"x": -180, "duration": d, "ease": "none"}, t0)


def car_svg(p, col="#ff5a5f", night=False):
    """side car facing right, 900 x 420, windows are holes so people inside show through"""
    body = ("M40 300 Q30 220 120 205 L250 200 Q300 70 420 64 L640 64 Q720 70 780 200 L860 215 Q900 230 896 300 "
            "Q900 340 860 345 L60 345 Q30 340 40 300z "
            "M300 196 Q340 100 420 96 L520 96 L520 196z M548 196 L548 96 L630 96 Q690 104 740 196z")
    wheels = "".join(f'<g transform="translate({x} 345)"><g id="{p}wh{k}"><circle r="62" fill="#2a2a3a"/><circle r="30" fill="#c8c8d8"/>'
                     f'<rect x="-6" y="-30" width="12" height="60" fill="#8a8a9a"/><rect x="-30" y="-6" width="60" height="12" fill="#8a8a9a"/></g></g>'
                     for k, x in enumerate((210, 700)))
    lights = ('<path d="M880 250 Q900 260 896 290 L860 290z" fill="#fff6a0"/>'
              + ('<path d="M896 270 L1400 190 L1400 380 L896 300z" fill="#fff6a0" opacity="0.25"/>' if night else ""))
    return (f'<svg viewBox="0 0 900 420" width="900" height="420" style="overflow:visible"><path d="{body}" fill="{col}" fill-rule="evenodd"/>'
            f'<path d="M60 300 L880 300" stroke="#fff" stroke-width="10" opacity="0.5"/><rect x="520" y="96" width="28" height="104" fill="{col}"/>'
            f'<rect x="440" y="230" width="60" height="10" rx="5" fill="#fff" opacity="0.7"/><rect x="620" y="230" width="60" height="10" rx="5" fill="#fff" opacity="0.7"/>'
            f'{lights}<rect x="30" y="270" width="22" height="30" rx="6" fill="#ffd23a"/>{wheels}</svg>')


# ============================================================================== beach / sunset
def _sea_sand(p, sea=("#3ab0e8", "#1f8fd8"), sand=("#ffe6a8", "#f2cc80"), sparkle=True):
    waves = f'<g id="{p}wv">' + "".join(f'<path d="M{x} 640 q40 -18 80 0 q40 18 80 0" fill="none" stroke="#fff" stroke-width="6" opacity="0.6"/>'
                                         for x in range(-160, 2080, 260)) + "</g>"
    spark = "".join(f'<path id="{p}sp{k}" d="M{x} {y} l6 -16 l6 16 l16 6 l-16 6 l-6 16 l-6 -16 l-16 -6z" fill="#fff" opacity="0.8"/>'
                    for k, (x, y) in enumerate(((300, 560), (760, 600), (1200, 570), (1580, 620), (980, 660)))) if sparkle else ""
    return (f'<defs>{grad(p + "sea", [(0, sea[0]), (1, sea[1])])}{grad(p + "sand", [(0, sand[0]), (1, sand[1])])}</defs>'
            f'<rect x="0" y="520" width="1920" height="260" fill="url(#{p}sea)"/>{waves}{spark}'
            f'<g id="{p}foam"><path d="M0 760 Q160 730 320 760 Q480 790 640 760 Q800 730 960 760 Q1120 790 1280 760 Q1440 730 1600 760 Q1760 790 1920 760 L1920 800 L0 800z" fill="#fff" opacity="0.85"/></g>'
            f'<path d="M0 770 Q480 750 960 772 Q1440 750 1920 772 L1920 1080 L0 1080z" fill="url(#{p}sand)"/>')


def beach(p):
    r = random.Random(11)
    dots = "".join(f'<circle cx="{r.uniform(0, 1920):.0f}" cy="{r.uniform(800, 1070):.0f}" r="{r.uniform(2, 4):.1f}" fill="#d9b06a"/>' for _ in range(160))
    umb = ('<g transform="translate(1600 900)"><rect x="-6" y="-330" width="12" height="340" fill="#8a5a3a"/>'
           '<path d="M-220 -300 Q0 -470 220 -300z" fill="#ff5a5f"/><path d="M-130 -300 Q0 -470 -40 -300z M40 -300 Q0 -470 130 -300z" fill="#fff"/>'
           '<path d="M-220 -300 Q-185 -280 -150 -300 Q-115 -280 -80 -300 Q-45 -280 -10 -300 Q25 -280 60 -300 Q95 -280 130 -300 Q165 -280 220 -300" fill="none" stroke="#c63c36" stroke-width="6"/></g>'
           '<g transform="translate(1600 960)"><rect x="-170" y="-40" width="340" height="80" rx="10" fill="#4aa8ff"/><rect x="-170" y="-40" width="340" height="16" fill="#fff" opacity="0.6"/>'
           '<rect x="-170" y="-8" width="340" height="16" fill="#fff" opacity="0.6"/></g>')
    shells = ('<g transform="translate(320 990)"><path d="M0 0 Q-30 -40 0 -50 Q30 -40 0 0z" fill="#ffb0c0"/></g>'
              '<g transform="translate(1180 1030)"><circle r="16" fill="#ffd0a0"/><circle r="8" fill="#ffb070"/></g>'
              '<g transform="translate(860 1010)"><path d="M-20 0 l20 -34 l20 34z" fill="#ff8a5a"/></g>')
    back = (f'{S}<defs>{grad(p + "sky", [(0, "#58b8ff"), (1, "#d8f2ff")])}</defs><rect width="1920" height="540" fill="url(#{p}sky)"/>'
            f'{sun(p + "sun", 1720, 150)}{cloud(p + "c1", 260, 140, 0.9)}{cloud(p + "c2", 860, 90, 0.7)}{cloud(p + "c3", 1260, 200, 0.6)}'
            f'<g transform="translate(560 470)"><path d="M-60 0 L60 0 L40 30 L-40 30z" fill="#fff"/><path d="M0 0 L0 -90 L50 -10z" fill="#ff5a5f"/></g>'
            f'{_sea_sand(p)}{dots}{shells}{palm(p + "palm", 180, 880, 1.15)}{umb}</svg>')
    return back, f'{S}</svg>'


def animate_beach(st, p, t0, t1):
    d = t1 - t0
    st.tw(f"#{p}sunR", {"rotation": 60, "svgOrigin": "0 0", "duration": d, "ease": "none"}, t0)
    for k, dx in ((1, 160), (2, -120), (3, 90)):
        st.tw(f"#{p}c{k}", {"x": dx, "duration": d, "ease": "none"}, t0)
    st.tw(f"#{p}wv", {"x": 80, "duration": 1.6, "yoyo": True, "repeat": int(d / 1.6), "ease": "sine.inOut"}, t0)
    st.tw(f"#{p}foam", {"y": 10, "duration": 1.3, "yoyo": True, "repeat": int(d / 1.3), "ease": "sine.inOut"}, t0)
    st.tw(f"#{p}palm", {"rotation": 4, "svgOrigin": "0 0", "duration": 2.0, "yoyo": True, "repeat": int(d / 2.0), "ease": "sine.inOut"}, t0)
    for k in range(5):
        st.tw(f"#{p}sp{k}", {"opacity": 0, "duration": 0.5, "yoyo": True, "repeat": int(d / 0.5), "ease": "sine.inOut"}, t0 + k * 0.23)


def sunset(p):
    back = (f'{S}<defs>{grad(p + "sky", [(0, "#ff6a5a"), (0.45, "#ff9a4a"), (0.8, "#ffd27a"), (1, "#ffe8a8")])}</defs>'
            f'<rect width="1920" height="560" fill="url(#{p}sky)"/>'
            f'<g id="{p}sunset">{sun(p + "sun", 960, 420, 120, face=True, col=("#fff3c0", "#ffb84a", "#ff7a3a"))}</g>'
            f'{cloud(p + "c1", 300, 150, 0.9, "#ffc0a0", "#ff9a8a")}{cloud(p + "c2", 1500, 120, 0.8, "#ffc0a0", "#ff9a8a")}'
            + _sea_sand(p, sea=("#ff9a6a", "#8a5ab0"), sand=("#f2c08a", "#d8a070"), sparkle=False)
            + f'<g id="{p}glit">' + "".join(f'<rect x="{960 - w / 2:.0f}" y="{y}" width="{w}" height="8" rx="4" fill="#fff3c0" opacity="0.7"/>' for y, w in ((560, 220), (600, 160), (640, 110), (680, 70), (720, 40))) + "</g>"
            + f'{palm(p + "palm", 160, 900, 1.2, sil=True)}{palm(p + "palm2", 1780, 920, 1.0, sil=True)}</svg>')
    return back, f'{S}</svg>'


def animate_sunset(st, p, t0, t1):
    d = t1 - t0
    st.tw(f"#{p}sunset", {"y": 150, "duration": d, "ease": "sine.in"}, t0)
    st.tw(f"#{p}glit", {"opacity": 0.4, "duration": 0.8, "yoyo": True, "repeat": int(d / 0.8), "ease": "sine.inOut"}, t0)
    st.tw(f"#{p}wv", {"x": 80, "duration": 1.8, "yoyo": True, "repeat": int(d / 1.8), "ease": "sine.inOut"}, t0)
    st.tw(f"#{p}palm", {"rotation": 3, "svgOrigin": "0 0", "duration": 2.2, "yoyo": True, "repeat": int(d / 2.2), "ease": "sine.inOut"}, t0)


# ============================================================================== sandcastle close-up
def castle(p):
    r = random.Random(5)
    dots = "".join(f'<circle cx="{r.uniform(0, 1920):.0f}" cy="{r.uniform(560, 1070):.0f}" r="{r.uniform(2, 5):.1f}" fill="#d9a85a"/>' for _ in range(220))
    back = (f'{S}<defs>{grad(p + "sky", [(0, "#6cc2ff"), (1, "#e0f4ff")])}{grad(p + "sea", [(0, "#3ab0e8"), (1, "#2a96d8")])}'
            f'{grad(p + "sand", [(0, "#ffe2a0"), (1, "#f0c070")])}</defs>'
            f'<rect width="1920" height="380" fill="url(#{p}sky)"/>{cloud(p + "c1", 400, 120, 0.8)}{cloud(p + "c2", 1400, 90, 0.6)}'
            f'<rect x="0" y="380" width="1920" height="150" fill="url(#{p}sea)"/>'
            f'<g id="{p}wv">' + "".join(f'<path d="M{x} 450 q40 -14 80 0 q40 14 80 0" fill="none" stroke="#fff" stroke-width="5" opacity="0.6"/>' for x in range(-160, 2080, 230)) + '</g>'
            f'<path d="M0 520 Q960 490 1920 520 L1920 1080 L0 1080z" fill="url(#{p}sand)"/>{dots}</svg>')
    mound = (f'{S}<path d="M-40 1080 L-40 930 Q300 860 700 900 Q1100 940 1500 890 Q1800 860 1960 920 L1960 1080z" fill="#f0c070"/>'
             f'<path d="M-40 940 Q300 870 700 910 Q1100 950 1500 900 Q1800 870 1960 930" fill="none" stroke="#ffe2a0" stroke-width="10" opacity="0.7"/></svg>')
    return back, mound


def castle_stages(p, cx=960, base=880):
    """sandcastle pieces in build order (each a <g id=p+'cs{k}'> to pop in)"""
    sand, dark, light = "#f2c37a", "#d9a058", "#ffe0a8"

    def tower(x, w, h, top):
        cren = "".join(f'<rect x="{x - w / 2 + k * w / 4:.0f}" y="{top - 22}" width="{w / 8:.0f}" height="24" fill="{sand}"/>' for k in range(0, 4))
        return (f'<rect x="{x - w / 2}" y="{top}" width="{w}" height="{base - top}" rx="8" fill="{sand}"/>{cren}'
                f'<rect x="{x - w / 2}" y="{top}" width="{w / 3:.0f}" height="{base - top}" fill="{light}" opacity="0.5"/>'
                f'<path d="M{x - 18} {base} v-50 a18 18 0 0 1 36 0 v50z" fill="{dark}"/>')
    parts = [
        f'<path d="M{cx - 330} {base} Q{cx} {base - 120} {cx + 330} {base} z" fill="{sand}"/>',
        tower(cx, 200, 170, base - 300),
        tower(cx - 230, 130, 120, base - 220),
        tower(cx + 230, 130, 120, base - 220),
        f'<rect x="{cx - 4}" y="{base - 420}" width="8" height="120" fill="#8a5a3a"/><path d="M{cx + 4} {base - 420} l80 24 l-80 24z" fill="#ff5a5f"/>',
    ]
    return "".join(f'<g id="{p}cs{k}">{s}</g>' for k, s in enumerate(parts))


# ============================================================================== shore (big wave)
def shore(p):
    back = (f'{S}<defs>{grad(p + "sky", [(0, "#58b8ff"), (1, "#d8f2ff")])}{grad(p + "sea", [(0, "#2a9ce0"), (1, "#56c4f0")])}'
            f'{grad(p + "sand", [(0, "#ffe6a8"), (1, "#f2cc80")])}</defs>'
            f'<rect width="1920" height="360" fill="url(#{p}sky)"/>{sun(p + "sun", 1700, 130, 70)}{cloud(p + "c1", 380, 130, 0.8)}'
            f'<rect x="0" y="340" width="1920" height="560" fill="url(#{p}sea)"/>'
            f'<g id="{p}wv">' + "".join(f'<path d="M{x} {y} q40 -16 80 0 q40 16 80 0" fill="none" stroke="#fff" stroke-width="6" opacity="0.55"/>'
                                         for y in (420, 520, 640) for x in range(-160 + (y % 3) * 60, 2080, 280)) + '</g>'
            f'<g id="{p}foam"><path d="M0 890 Q120 860 240 890 Q360 920 480 890 Q600 860 720 890 Q840 920 960 890 Q1080 860 1200 890 Q1320 920 1440 890 Q1560 860 1680 890 Q1800 920 1920 890 L1920 930 L0 930z" fill="#fff"/></g>'
            f'<path d="M0 905 Q960 885 1920 905 L1920 1080 L0 1080z" fill="url(#{p}sand)"/></svg>')
    return back, f'{S}</svg>'


def big_wave(p):
    return (f'<svg viewBox="0 0 1300 520" width="1300" height="520" style="overflow:visible"><path d="M0 520 L0 300 Q120 120 360 90 Q600 70 760 200 '
            f'Q820 250 780 300 Q740 330 700 290 Q640 220 560 250 Q900 250 1300 380 L1300 520z" fill="#3ab0e8"/>'
            f'<path d="M360 90 Q600 70 760 200 Q820 250 780 300 Q740 330 700 290 Q640 220 560 250" fill="#fff" opacity="0.9"/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="{r_}" fill="#fff"/>' for x, y, r_ in ((780, 180, 22), (820, 230, 16), (740, 140, 14), (860, 280, 12)))
            + '</svg>')


def animate_shore(st, p, t0, t1):
    d = t1 - t0
    st.tw(f"#{p}wv", {"x": 90, "duration": 1.5, "yoyo": True, "repeat": int(d / 1.5), "ease": "sine.inOut"}, t0)
    st.tw(f"#{p}foam", {"y": 12, "duration": 1.2, "yoyo": True, "repeat": int(d / 1.2), "ease": "sine.inOut"}, t0)


# ============================================================================== under the sea
def under(p):
    r = random.Random(21)
    rays = f'<g id="{p}rays">' + "".join(f'<path d="M{x} -20 L{x + 140} -20 L{x + 340} 1080 L{x + 120} 1080z" fill="#fff" opacity="0.08"/>' for x in range(-200, 2000, 380)) + "</g>"
    weeds = ""
    for k, (x, h, c) in enumerate(((120, 380, "#2fb84a"), (260, 280, "#3fc85a"), (520, 330, "#2aa04a"), (1380, 360, "#2fb84a"), (1560, 300, "#3fc85a"), (1800, 400, "#2aa04a"))):
        weeds += (f'<g transform="translate({x} 1040)"><g id="{p}wd{k}"><path d="M0 0 Q-40 {-h * 0.3:.0f} 0 {-h * 0.5:.0f} Q40 {-h * 0.7:.0f} 0 {-h} '
                  f'Q24 {-h * 0.7:.0f} 14 {-h * 0.5:.0f} Q-20 {-h * 0.3:.0f} 18 0z" fill="{c}"/></g></g>')
    rocks = ('<path d="M600 1080 Q620 960 760 940 Q900 950 920 1080z" fill="#7a6a9a"/><path d="M1100 1080 Q1120 990 1220 980 Q1320 990 1330 1080z" fill="#8a7aaa"/>'
             '<circle cx="700" cy="980" r="16" fill="#ff7ac6"/><circle cx="740" cy="960" r="12" fill="#ffd23a"/>')
    coral = ('<g transform="translate(1000 1050)"><path d="M0 0 L0 -120 M0 -60 L-50 -110 M0 -80 L50 -140 M-50 -110 L-60 -150 M50 -140 L70 -170" stroke="#ff7a8a" stroke-width="22" stroke-linecap="round"/></g>'
             '<g transform="translate(400 1050)"><path d="M0 0 L0 -90 M0 -50 L40 -100 M0 -40 L-40 -80" stroke="#ff9a4a" stroke-width="18" stroke-linecap="round"/></g>')
    bubbles = f'<g id="{p}bub">' + "".join(f'<circle id="{p}bb{k}" cx="{r.uniform(40, 1880):.0f}" cy="{r.uniform(1080, 1200):.0f}" r="{r.uniform(6, 16):.0f}" '
                                            f'fill="none" stroke="#fff" stroke-width="3" opacity="0.7"/>' for k in range(26)) + "</g>"
    back = (f'{S}<defs>{grad(p + "sea", [(0, "#4ac8f0"), (0.5, "#1f8fd8"), (1, "#0a4a9a")])}{grad(p + "floor", [(0, "#f2d08a"), (1, "#d8a85a")])}</defs>'
            f'<rect width="1920" height="1080" fill="url(#{p}sea)"/>{rays}'
            f'<path d="M0 1000 Q480 960 960 990 Q1440 960 1920 1000 L1920 1080 L0 1080z" fill="url(#{p}floor)"/>{rocks}{coral}{weeds}{bubbles}</svg>')
    return back, f'{S}</svg>'


def fish_svg(col, stripe):
    return (f'<svg viewBox="-90 -60 180 120" width="180" height="120" style="overflow:visible"><path d="M-40 0 L-86 -40 L-80 0 L-86 40z" fill="{col}"/>'
            f'<ellipse cx="10" cy="0" rx="62" ry="44" fill="{col}"/><path d="M-6 -44 Q2 0 -6 44" stroke="{stripe}" stroke-width="12" fill="none"/>'
            f'<path d="M24 -42 Q30 0 24 42" stroke="{stripe}" stroke-width="8" fill="none"/><circle cx="44" cy="-10" r="11" fill="#fff"/>'
            f'<circle cx="47" cy="-10" r="6" fill="#1a1a2a"/><path d="M58 12 Q64 18 56 22" stroke="#1a1a2a" stroke-width="3" fill="none"/></svg>')


def crab_svg():
    return ('<svg viewBox="-110 -90 220 160" width="220" height="160" style="overflow:visible">'
            + "".join(f'<path d="M{s * 40} 20 L{s * 90} 60 M{s * 30} 30 L{s * 70} 70 M{s * 20} 34 L{s * 46} 74" stroke="#e8322c" stroke-width="8" stroke-linecap="round"/>' for s in (-1, 1))
            + '<g class="clawL"><path d="M-50 -10 L-80 -50" stroke="#e8322c" stroke-width="10"/><path d="M-80 -50 Q-110 -70 -96 -90 L-80 -64 L-70 -84 Q-56 -66 -80 -50z" fill="#ff4a3a"/></g>'
            '<g class="clawR"><path d="M50 -10 L80 -50" stroke="#e8322c" stroke-width="10"/><path d="M80 -50 Q110 -70 96 -90 L80 -64 L70 -84 Q56 -66 80 -50z" fill="#ff4a3a"/></g>'
            '<ellipse cx="0" cy="10" rx="66" ry="40" fill="#ff4a3a"/><path d="M-14 -24 L-18 -50 M14 -24 L18 -50" stroke="#e8322c" stroke-width="6"/>'
            '<circle cx="-18" cy="-54" r="12" fill="#fff"/><circle cx="18" cy="-54" r="12" fill="#fff"/><circle cx="-16" cy="-54" r="6" fill="#1a1a2a"/>'
            '<circle cx="20" cy="-54" r="6" fill="#1a1a2a"/><path d="M-16 18 Q0 30 16 18" stroke="#8a1a14" stroke-width="5" fill="none" stroke-linecap="round"/></svg>')


def octopus_svg():
    arms = "".join(f'<g class="oarm{k}"><path d="M{-60 + k * 24} 30 Q{-80 + k * 30} 110 {-70 + k * 26} 150 Q{-50 + k * 26} 160 {-46 + k * 26} 140 '
                   f'Q{-46 + k * 24} 90 {-36 + k * 24} 30z" fill="#a259ff"/></g>' for k in range(6))
    return ('<svg viewBox="-130 -140 260 310" width="260" height="310" style="overflow:visible">'
            f'{arms}<ellipse cx="0" cy="-30" rx="100" ry="96" fill="#b47aff"/><ellipse cx="-30" cy="-70" rx="24" ry="16" fill="#fff" opacity="0.4"/>'
            '<circle cx="-34" cy="-30" r="20" fill="#fff"/><circle cx="34" cy="-30" r="20" fill="#fff"/><circle cx="-30" cy="-26" r="11" fill="#1a1a2a"/>'
            '<circle cx="38" cy="-26" r="11" fill="#1a1a2a"/><circle cx="-26" cy="-32" r="4" fill="#fff"/><circle cx="42" cy="-32" r="4" fill="#fff"/>'
            '<path d="M-24 14 Q0 34 24 14" stroke="#5a2a8a" stroke-width="6" fill="none" stroke-linecap="round"/>'
            '<ellipse cx="-62" cy="4" rx="16" ry="10" fill="#ff8ab8" opacity="0.6"/><ellipse cx="62" cy="4" rx="16" ry="10" fill="#ff8ab8" opacity="0.6"/></svg>')


def animate_under(st, p, t0, t1):
    d = t1 - t0
    st.tw(f"#{p}rays", {"x": 60, "opacity": 0.6, "duration": 3.0, "yoyo": True, "repeat": int(d / 3), "ease": "sine.inOut"}, t0)
    for k in range(6):
        st.tw(f"#{p}wd{k}", {"skewX": 8 if k % 2 else -8, "svgOrigin": "0 0", "duration": 1.6 + k * 0.15, "yoyo": True, "repeat": int(d / 1.6), "ease": "sine.inOut"}, t0)
    for k in range(26):
        dur = 3.2 + (k % 5) * 0.6
        st.tw(f"#{p}bb{k}", {"y": -1300, "x": 30 if k % 2 else -30, "duration": dur, "repeat": int(d / dur) + 1, "ease": "none"}, t0 + (k % 9) * 0.35)


# ============================================================================== ice-cream van
def van(p):
    stripes = "".join(f'<rect x="{x}" y="430" width="60" height="40" fill="{c}"/>' for x, c in zip(range(1060, 1660, 60), ["#ff7ac6", "#fff"] * 6))
    vansvg = (f'<g transform="translate(0 0)"><rect x="1040" y="420" width="640" height="380" rx="40" fill="#fff4f8"/>{stripes}'
              f'<path d="M1040 430 Q1360 360 1680 430 L1680 470 L1040 470z" fill="#ff7ac6"/>'
              f'<rect x="1100" y="500" width="380" height="200" rx="20" fill="#ffd9e8"/><rect x="1100" y="500" width="380" height="200" rx="20" fill="none" stroke="#ff7ac6" stroke-width="8"/>'
              f'<rect x="1090" y="690" width="400" height="22" rx="8" fill="#ff7ac6"/>'
              f'<g transform="translate(1580 540)"><rect x="-50" y="-40" width="100" height="120" rx="14" fill="#bfe6ff" stroke="#ff7ac6" stroke-width="8"/></g>'
              f'<g transform="translate(1360 300)"><path d="M-40 80 L40 80 L0 180z" fill="#e8a868"/><circle cx="-14" cy="60" r="34" fill="#ff9ad0"/>'
              f'<circle cx="18" cy="50" r="34" fill="#8ad0ff"/><circle cx="2" cy="22" r="30" fill="#fff6b0"/><circle cx="4" cy="-14" r="12" fill="#ff3b3b"/></g>'
              f'<g transform="translate(1220 410)"><g id="{p}bell"><path d="M-22 0 Q-24 -40 0 -44 Q24 -40 22 0z" fill="#ffd23a"/><circle cy="6" r="8" fill="#ffb400"/></g></g>'
              + "".join(f'<g transform="translate({x} 810)"><circle r="56" fill="#2a2a3a"/><circle r="26" fill="#c8c8d8"/></g>' for x in (1160, 1560)) + '</g>')
    back = (f'{S}<defs>{grad(p + "sky", [(0, "#7cc8ff"), (1, "#e6f6ff")])}</defs><rect width="1920" height="640" fill="url(#{p}sky)"/>'
            f'{sun(p + "sun", 300, 140, 70)}{cloud(p + "c1", 820, 120, 0.8)}'
            f'<rect x="0" y="520" width="1920" height="120" fill="#3ab0e8"/>'
            f'<g id="{p}wv">' + "".join(f'<path d="M{x} 570 q40 -14 80 0 q40 14 80 0" fill="none" stroke="#fff" stroke-width="5" opacity="0.6"/>' for x in range(-160, 2080, 260)) + '</g>'
            f'<rect x="0" y="630" width="1920" height="40" fill="#c8b8a8"/>'
            + "".join(f'<rect x="{x}" y="600" width="14" height="40" fill="#fff"/>' for x in range(0, 1920, 90))
            + '<rect x="0" y="596" width="1920" height="10" fill="#fff"/>'
            f'<rect x="0" y="670" width="1920" height="410" fill="#e8d6b8"/>'
            + "".join(f'<rect x="{x}" y="{y}" width="160" height="80" fill="none" stroke="#d6c2a0" stroke-width="4"/>' for x in range(0, 1920, 160) for y in range(670, 1080, 80))
            + f'{vansvg}</svg>')
    return back, f'{S}</svg>'


def cone_svg(col):
    return (f'<svg viewBox="-60 -80 120 200" width="120" height="200" style="overflow:visible"><path d="M-36 0 L36 0 L0 110z" fill="#e8a868"/>'
            f'<path d="M-24 18 L18 60 M-12 48 L24 18 M-30 4 L8 96" stroke="#c88848" stroke-width="4"/>'
            f'<circle cx="0" cy="-24" r="44" fill="{col}"/><circle cx="-14" cy="-38" r="12" fill="#fff" opacity="0.5"/>'
            f'<path d="M-40 -10 Q-40 18 -26 14 Q-20 30 -10 12 Q0 26 10 8 Q24 24 30 6 Q42 14 40 -10z" fill="{col}"/></svg>')


def animate_van(st, p, t0, t1):
    d = t1 - t0
    st.tw(f"#{p}wv", {"x": 80, "duration": 1.6, "yoyo": True, "repeat": int(d / 1.6), "ease": "sine.inOut"}, t0)
    st.tw(f"#{p}c1", {"x": 140, "duration": d, "ease": "none"}, t0)


def shell_svg(col):
    return (f'<svg viewBox="-50 -50 100 100" width="100" height="100" style="overflow:visible"><path d="M0 40 Q-46 10 -36 -24 Q-20 -46 0 -40 Q20 -46 36 -24 Q46 10 0 40z" fill="{col}"/>'
            f'<path d="M0 40 L-24 -30 M0 40 L-8 -40 M0 40 L8 -40 M0 40 L24 -30" stroke="#fff" stroke-width="4" opacity="0.7"/></svg>')


def bucket_svg():
    return ('<svg viewBox="-80 -80 160 160" width="160" height="160" style="overflow:visible"><path d="M-60 -40 Q0 -110 60 -40" fill="none" stroke="#ffd23a" stroke-width="8"/>'
            '<path d="M-60 -40 L60 -40 L46 70 L-46 70z" fill="#ff5a5f"/><rect x="-64" y="-50" width="128" height="20" rx="8" fill="#ff8a8a"/></svg>')
