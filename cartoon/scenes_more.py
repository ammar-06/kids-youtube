"""More living backgrounds, same layer system as scene2d (sky / far = behind the camera with parallax,
mid = inside the camera behind the cast, front = in front of the cast's feet).

    playroom   cosy indoor room: wallpaper, window with drifting clouds, bunting, clock, shelf of toys, rug, toys
    park       golden-afternoon park: warm sky, hills, pond with ripples, big oak tree, bench, path, lamp post
    rain       rainy street: grey sky that clears to blue, colourful houses, street, puddles, lamp, mailbox
add_to(st, theme, crop) / animate(st, theme, D, beat) mirror scene2d.
"""
import math
import random

SVG = '<svg width="1920" height="1080" viewBox="0 0 1920 1080" style="overflow:visible">'


def _fit(svg, W, H, crop):
    if (W, H) == (1920, 1080) and not crop:
        return svg
    vb = crop or "0 0 1920 1080"
    return svg.replace(SVG, f'<svg width="{W}" height="{H}" viewBox="{vb}" preserveAspectRatio="xMidYMid slice" style="overflow:visible">', 1)


def flower(x, y, s, col, cls="fl"):
    pet = "".join(f'<ellipse cx="{9 * math.cos(a):.1f}" cy="{9 * math.sin(a):.1f}" rx="8" ry="6" '
                  f'transform="rotate({math.degrees(a):.0f} {9 * math.cos(a):.1f} {9 * math.sin(a):.1f})" fill="{col}"/>' for a in (0, 1.26, 2.51, 3.77, 5.03))
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g class="{cls}"><path d="M0 0 Q-3 22 0 40" stroke="#3f9a32" stroke-width="4" fill="none"/>'
            f'{pet}<circle r="6" fill="#ffb400"/></g></g>')


def cloud(i, x, y, s, col="#fff", shade="#e6f4ff"):
    return (f'<g id="cl{i}" transform="translate({x} {y}) scale({s})"><g><ellipse cx="0" cy="8" rx="120" ry="34" fill="{shade}"/>'
            f'<ellipse cx="0" cy="0" rx="90" ry="40" fill="{col}"/><ellipse cx="-62" cy="12" rx="60" ry="30" fill="{col}"/>'
            f'<ellipse cx="64" cy="10" rx="64" ry="32" fill="{col}"/><ellipse cx="12" cy="-28" rx="56" ry="38" fill="{col}"/></g></g>')


# =============================================================================================== playroom
def playroom_layers(seed=3):
    r = random.Random(seed)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="7" fill="#fff" opacity="0.5"/>' for x in range(30, 1920, 90) for y in range(40 + (x // 90 % 2) * 45, 880, 90))
    wall = (f'{SVG}<defs><linearGradient id="wallG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe3ec"/><stop offset="1" stop-color="#ffd0de"/></linearGradient></defs>'
            f'<rect width="1920" height="1080" fill="url(#wallG)"/>{dots}'
            f'<rect x="0" y="760" width="1920" height="26" fill="#fff6f0"/><rect x="0" y="786" width="1920" height="100" fill="#ffc4d4"/></svg>')
    # far: window (with its own sky), bunting, clock, pictures, shelf
    win_x, win_y = 1180, 150
    window = (f'<g transform="translate({win_x} {win_y})"><rect x="-14" y="-14" width="528" height="408" rx="22" fill="#fff"/>'
              f'<clipPath id="winC"><rect width="500" height="380" rx="12"/></clipPath><g clip-path="url(#winC)">'
              f'<rect width="500" height="380" fill="#8fd3ff"/><circle cx="400" cy="80" r="46" fill="#ffd84a"/>'
              f'<g id="wincl">{cloud(10, 120, 90, 0.6)}{cloud(11, 330, 170, 0.45)}{cloud(12, -60, 200, 0.5)}</g>'
              f'<path d="M0 300 Q130 250 250 290 Q380 240 500 280 L500 380 L0 380z" fill="#8ed36a"/>'
              f'<circle cx="80" cy="280" r="40" fill="#5fbf4a"/><rect x="74" y="300" width="12" height="40" fill="#8a6a44"/></g>'
              f'<rect x="242" y="0" width="16" height="380" fill="#fff"/><rect x="0" y="182" width="500" height="16" fill="#fff"/>'
              f'<g id="curtL"><path d="M-40 -30 Q30 150 -10 400 L-90 400 Q-60 150 -90 -30z" fill="#8ad0c8"/></g>'
              f'<g id="curtR"><path d="M540 -30 Q470 150 510 400 L590 400 Q560 150 590 -30z" fill="#8ad0c8"/></g>'
              f'<rect x="-100" y="-44" width="700" height="18" rx="9" fill="#c98a5a"/></g>')
    cols = ["#ff5a5f", "#ffbf00", "#2fb84a", "#1f8fff", "#a259ff"]
    bunting = '<g id="bunting"><path d="M0 40 Q480 120 960 50 Q1440 120 1920 40" fill="none" stroke="#c98a5a" stroke-width="5"/>'
    for i in range(26):
        x = 40 + i * 72
        y = 40 + 60 * math.sin(math.pi * ((x % 960) / 960)) + 8
        bunting += f'<path d="M{x - 26} {y:.0f} L{x + 26} {y:.0f} L{x} {y + 56:.0f}z" fill="{cols[i % 5]}"/>'
    bunting += "</g>"
    clock = ('<g transform="translate(340 250)"><circle r="78" fill="#fff" stroke="#ff8a00" stroke-width="12"/>'
             + "".join(f'<circle cx="{58 * math.cos(a):.1f}" cy="{58 * math.sin(a):.1f}" r="5" fill="#5a3a6a"/>' for a in [k * math.pi / 6 for k in range(12)])
             + '<rect id="clkM" x="-4" y="-58" width="8" height="58" rx="4" fill="#5a3a6a"/><rect id="clkH" x="-5" y="-38" width="10" height="38" rx="5" fill="#ff5a5f"/>'
             '<circle r="9" fill="#5a3a6a"/></g>')
    pics = ('<g transform="translate(620 200)"><rect x="-70" y="-56" width="140" height="112" rx="10" fill="#fff" stroke="#ffbf00" stroke-width="10"/>'
            '<circle cx="-20" cy="-6" r="22" fill="#ffd84a"/><path d="M-60 46 L-10 0 L20 30 L40 12 L62 46z" fill="#5fbf4a"/></g>'
            '<g transform="translate(820 260)"><rect x="-50" y="-60" width="100" height="120" rx="10" fill="#fff" stroke="#1f8fff" stroke-width="10"/>'
            '<path d="M0 -30 l9 18 20 3 -15 14 4 20 -18 -10 -18 10 4 -20 -15 -14 20 -3z" fill="#ff5a8a"/></g>')
    shelf = ('<g transform="translate(150 560)"><rect x="-40" y="0" width="420" height="22" rx="6" fill="#c98a5a"/>'
             '<rect x="-20" y="-70" width="60" height="70" rx="8" fill="#ff5a5f"/><rect x="50" y="-90" width="50" height="90" rx="8" fill="#1f8fff"/>'
             '<rect x="110" y="-60" width="70" height="60" rx="8" fill="#ffbf00"/>'
             '<g transform="translate(250 -40)"><circle r="40" fill="#c98a3a"/><circle cx="-28" cy="-30" r="16" fill="#c98a3a"/><circle cx="28" cy="-30" r="16" fill="#c98a3a"/>'
             '<circle cx="-12" cy="-6" r="5" fill="#2a1a10"/><circle cx="12" cy="-6" r="5" fill="#2a1a10"/><ellipse cx="0" cy="10" rx="12" ry="9" fill="#e8c08a"/></g></g>')
    far = f'{SVG}{bunting}{window}{clock}{pics}{shelf}</svg>'
    # mid: wooden floor, rug, toy box, block tower, ball, lamp, plant
    planks = "".join(f'<rect x="0" y="{y}" width="1920" height="2" fill="#b8804e" opacity="0.5"/>' for y in range(905, 1080, 34))
    planks += "".join(f'<rect x="{x}" y="{905 + (x // 300 % 5) * 34}" width="2" height="34" fill="#b8804e" opacity="0.5"/>' for x in range(150, 1920, 300))
    rug = ('<ellipse cx="960" cy="985" rx="820" ry="90" fill="#7fc8ff"/><ellipse cx="960" cy="985" rx="760" ry="72" fill="none" stroke="#fff" stroke-width="8" stroke-dasharray="26 18"/>'
           '<ellipse cx="960" cy="985" rx="600" ry="50" fill="#a6dcff"/>')
    toybox = ('<g transform="translate(1870 760)"><rect x="-120" y="0" width="240" height="150" rx="16" fill="#ff8a00"/><rect x="-130" y="-20" width="260" height="34" rx="10" fill="#ff5a5f"/>'
              '<circle cx="0" cy="70" r="30" fill="#ffd84a"/><path d="M0 50 l6 13 14 2 -10 10 2 14 -12 -7 -12 7 2 -14 -10 -10 14 -2z" fill="#ff5a8a"/></g>')
    blocks = ""
    for k, (bx, by, c, letter) in enumerate(((150, 860, "#ff5a5f", "A"), (230, 860, "#1f8fff", "B"), (190, 782, "#2fb84a", "C"))):
        blocks += (f'<g transform="translate({bx} {by})"><rect x="-38" y="-38" width="76" height="76" rx="10" fill="{c}"/>'
                   f'<text x="0" y="18" text-anchor="middle" font-family="Rounded,sans-serif" font-weight="700" font-size="48" fill="#fff">{letter}</text></g>')
    lamp = ('<g transform="translate(1860 560)"><rect x="-6" y="0" width="12" height="340" fill="#c98a5a"/><path d="M-70 0 L70 0 L44 -100 L-44 -100z" fill="#ffe27a"/>'
            '<ellipse cx="0" cy="340" rx="50" ry="12" fill="#c98a5a"/></g>')
    plant = ('<g transform="translate(60 830)"><path d="M-40 0 L40 0 L30 70 L-30 70z" fill="#ff8a00"/>'
             '<g class="leafy"><path d="M0 0 Q-60 -80 -20 -150 Q0 -80 0 0z M0 0 Q60 -90 30 -160 Q4 -90 0 0z M0 0 Q-10 -120 10 -190 Q16 -110 0 0z" fill="#3fb34a"/></g></g>')
    mid = (f'{SVG}<rect x="0" y="886" width="1920" height="200" fill="#d9a36a"/>{planks}{rug}{toybox}{blocks}{plant}'
           f'<g id="ball" transform="translate(1440 930)"><g id="ballspin"><circle r="40" fill="#ff5a5f"/><path d="M-40 0 Q0 -30 40 0 M-40 0 Q0 30 40 0" stroke="#fff" stroke-width="8" fill="none"/>'
           f'<path d="M0 -40 L0 40" stroke="#ffd84a" stroke-width="8"/></g></g></svg>')
    front = (f'{SVG}<g transform="translate(110 1050)"><rect x="-60" y="-34" width="120" height="44" rx="14" fill="#1f8fff"/><rect x="-36" y="-62" width="70" height="34" rx="10" fill="#7fc8ff"/>'
             f'<circle cx="-34" cy="12" r="18" fill="#333"/><circle cx="34" cy="12" r="18" fill="#333"/></g>'
             f'<g transform="translate(1800 1050) rotate(12)"><rect x="-40" y="-40" width="80" height="80" rx="10" fill="#a259ff"/>'
             f'<text x="0" y="18" text-anchor="middle" font-family="Rounded,sans-serif" font-weight="700" font-size="50" fill="#fff">D</text></g></svg>')
    return wall, far, mid, front


def playroom_animate(st, D, beat):
    st.tw("#clkM", {"rotation": 360 * D / 20, "svgOrigin": "0 0", "duration": D, "ease": "none"}, 0)
    st.tw("#clkH", {"rotation": 360 * D / 240, "svgOrigin": "0 0", "duration": D, "ease": "none"}, 0)
    st.tw("#wincl", {"x": 140, "duration": D, "ease": "none"}, 0)
    st.tw("#bunting", {"y": 6, "duration": beat * 2, "yoyo": True, "repeat": int(D / (beat * 2)), "ease": "sine.inOut"}, 0)
    st.tw("#curtL", {"skewX": 2, "duration": 2.6, "yoyo": True, "repeat": int(D / 2.6), "ease": "sine.inOut"}, 0)
    st.tw("#curtR", {"skewX": -2, "duration": 2.9, "yoyo": True, "repeat": int(D / 2.9), "ease": "sine.inOut"}, 0)
    st.tw(".leafy", {"rotation": 4, "svgOrigin": "0 0", "duration": 2.2, "yoyo": True, "repeat": int(D / 2.2), "ease": "sine.inOut"}, 0)
    t = 14
    while t < D - 10:   # the ball rolls across now and then
        st.tw("#ball", {"x": -160, "duration": 1.6, "ease": "power1.inOut"}, t)
        st.tw("#ballspin", {"rotation": -260, "svgOrigin": "0 0", "duration": 1.6, "ease": "power1.inOut"}, t)
        st.tw("#ball", {"x": 0, "duration": 1.6, "ease": "power1.inOut"}, t + 9)
        st.tw("#ballspin", {"rotation": 0, "svgOrigin": "0 0", "duration": 1.6, "ease": "power1.inOut"}, t + 9)
        t += 24


# =============================================================================================== park
def park_layers(seed=4):
    r = random.Random(seed)
    sky = (f'{SVG}<defs><linearGradient id="pSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7ec8ff"/><stop offset="0.7" stop-color="#ffe0b0"/>'
           f'<stop offset="1" stop-color="#ffd09a"/></linearGradient><radialGradient id="pSun"><stop offset="0" stop-color="#fff7c0"/><stop offset="1" stop-color="#ffb43a"/></radialGradient></defs>'
           f'<rect width="1920" height="1080" fill="url(#pSky)"/>'
           f'<g id="sun" transform="translate(1730 150)"><g id="sunrays">' + "".join(f'<path d="M-9 -150 L0 -104 L9 -150 Q0 -160 -9 -150z" fill="#ffd36a" transform="rotate({a})"/>' for a in range(0, 360, 30)) + '</g>'
           '<circle r="86" fill="url(#pSun)"/><ellipse cx="-28" cy="-12" rx="8" ry="11" fill="#7a4a12"/><ellipse cx="28" cy="-12" rx="8" ry="11" fill="#7a4a12"/>'
           '<path d="M-30 18 Q0 46 30 18" fill="none" stroke="#7a4a12" stroke-width="6" stroke-linecap="round"/></g>'
           + cloud(0, 260, 140, 1.0, "#fff8ef", "#ffe9d2") + cloud(1, 820, 90, 0.75, "#fff8ef", "#ffe9d2") + cloud(2, 1420, 210, 0.9, "#fff8ef", "#ffe9d2")
           + cloud(3, 1180, 60, 0.5, "#fff8ef", "#ffe9d2") + cloud(4, 560, 220, 0.45, "#fff8ef", "#ffe9d2") + '</svg>')
    far = (f'{SVG}<path d="M0 700 Q300 600 640 660 Q980 560 1320 640 Q1640 580 1920 630 L1920 1080 L0 1080z" fill="#b9de7a"/>'
           + "".join(f'<g transform="translate({x:.0f} {y:.0f})"><rect x="-4" y="-6" width="8" height="24" fill="#8a6a44"/><circle cy="-22" r="22" fill="{c}"/></g>'
                     for x, y, c in ((r.uniform(30, 1880), r.uniform(640, 700), r.choice(["#7cc356", "#6ab84a", "#8fcf5e"])) for _ in range(16)))
           + '<path d="M0 760 Q480 700 960 750 Q1440 690 1920 740 L1920 1080 L0 1080z" fill="#a9d86c"/></svg>')
    oak = ('<g transform="translate(1520 880)"><path d="M-34 60 Q-26 -60 -30 -150 L30 -150 Q26 -60 34 60z" fill="#8a5a34"/>'
           '<path d="M-10 -120 Q-70 -170 -110 -200 M10 -130 Q70 -180 120 -190" stroke="#8a5a34" stroke-width="20" fill="none" stroke-linecap="round"/>'
           '<g id="oaktop"><circle cx="0" cy="-290" r="170" fill="#5aae3e"/><circle cx="-140" cy="-220" r="110" fill="#52a438"/><circle cx="150" cy="-230" r="118" fill="#62b846"/>'
           '<circle cx="-40" cy="-400" r="96" fill="#6cc250"/><circle cx="70" cy="-380" r="84" fill="#74c858"/><circle cx="-80" cy="-330" r="50" fill="#84d266" opacity="0.6"/></g></g>')
    pond = ('<g transform="translate(560 960)"><ellipse rx="300" ry="58" fill="#5ab4e8"/><ellipse rx="300" ry="58" fill="none" stroke="#3a90c8" stroke-width="6"/>'
            '<ellipse id="rip1" rx="60" ry="12" fill="none" stroke="#bfe8ff" stroke-width="4"/><ellipse id="rip2" cx="120" cy="10" rx="40" ry="8" fill="none" stroke="#bfe8ff" stroke-width="4"/>'
            '<g transform="translate(-180 -14)"><ellipse rx="34" ry="12" fill="#3fa34a"/><path d="M0 -4 l10 -10" stroke="#2a7a34" stroke-width="3"/></g>'
            '<g transform="translate(200 -6)"><ellipse rx="28" ry="10" fill="#3fa34a"/><circle cx="6" cy="-10" r="9" fill="#ff7ac6"/></g></g>')
    bench = ('<g transform="translate(1120 880)"><rect x="-130" y="-60" width="260" height="20" rx="8" fill="#c97a3a"/><rect x="-130" y="-30" width="260" height="20" rx="8" fill="#c97a3a"/>'
             '<rect x="-140" y="0" width="280" height="18" rx="8" fill="#b06a30"/><rect x="-120" y="18" width="14" height="40" fill="#5a4a4a"/><rect x="106" y="18" width="14" height="40" fill="#5a4a4a"/></g>')
    lampp = ('<g transform="translate(250 900)"><rect x="-7" y="-300" width="14" height="300" fill="#4a5a6a"/><rect x="-26" y="-340" width="52" height="46" rx="10" fill="#ffe9a0" stroke="#4a5a6a" stroke-width="7"/>'
             '<ellipse cx="0" cy="0" rx="26" ry="8" fill="#4a5a6a"/></g>')
    path = '<path d="M760 1080 Q860 960 980 900 L1060 900 Q1040 980 1180 1080z" fill="#f2d6a0"/>'
    beds = "".join(flower(x, y, s, c) for x, y, s, c in ((r.uniform(10, 1910), r.uniform(905, 965), r.uniform(0.7, 1.0), r.choice(["#ff6f91", "#ffd23a", "#ffffff", "#b38cff", "#ff9a3a"])) for _ in range(26)))
    tufts = "".join(f'<path d="M{x:.0f} {y:.0f} q3 -16 7 0 q4 -20 8 0 q4 -14 7 0" fill="#4fae3c"/>' for x, y in ((r.uniform(0, 1920), r.uniform(900, 1060)) for _ in range(80)))
    mid = (f'{SVG}<defs><linearGradient id="pGrass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9ad860"/><stop offset="1" stop-color="#62b23a"/></linearGradient></defs>'
           f'{oak}{lampp}{bench}<path d="M0 880 Q480 862 960 872 Q1440 860 1920 876 L1920 1080 L0 1080z" fill="url(#pGrass)"/>{path}{pond}{tufts}{beds}</svg>')
    front = f'{SVG}' + "".join(flower(x, 1050 + r.uniform(-12, 8), r.uniform(1.4, 1.8), r.choice(["#ff6f91", "#ffd23a", "#b38cff", "#ffffff"])) for x in list(range(40, 330, 75)) + list(range(1620, 1920, 75))) + '</svg>'
    return sky, far, mid, front


def park_animate(st, D, beat):
    st.tw("#sunrays", {"rotation": 360 * D / 40, "svgOrigin": "0 0", "duration": D, "ease": "none"}, 0)
    for i, dx in enumerate((220, -180, 160, -110, 120)):
        st.tw(f"#cl{i} > g", {"x": dx, "duration": D, "ease": "none"}, 0)
    st.tw("#oaktop", {"rotation": 1.2, "svgOrigin": "0 0", "duration": 2.8, "yoyo": True, "repeat": int(D / 2.8), "ease": "sine.inOut"}, 0)
    for k, rid in enumerate(("#rip1", "#rip2")):
        st.tw(rid, {"scale": 1.8, "opacity": 0, "svgOrigin": "0 0" if k == 0 else "120 10", "duration": 2.2, "repeat": int(D / 2.2), "ease": "power1.out"}, k * 1.1)
    st.tw(".fl", {"rotation": 7, "transformOrigin": "50% 100%", "duration": beat * 2, "yoyo": True, "repeat": int(D / (beat * 2)), "ease": "sine.inOut", "stagger": 0.05}, 0)


# =============================================================================================== rainy street
def rain_layers(seed=5):
    r = random.Random(seed)
    sky = (f'{SVG}<defs><linearGradient id="rBlue" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6cc2ff"/><stop offset="1" stop-color="#d8f1ff"/></linearGradient>'
           f'<linearGradient id="rGrey" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7f8ea8"/><stop offset="1" stop-color="#c4cedc"/></linearGradient>'
           f'<radialGradient id="rSun"><stop offset="0" stop-color="#fff7b0"/><stop offset="1" stop-color="#ffb41e"/></radialGradient></defs>'
           f'<rect width="1920" height="1080" fill="url(#rBlue)"/>'
           f'<g id="sun" transform="translate(1730 150)"><g id="sunrays">' + "".join(f'<path d="M-9 -150 L0 -104 L9 -150 Q0 -160 -9 -150z" fill="#ffe36a" transform="rotate({a})"/>' for a in range(0, 360, 30)) + '</g>'
           '<circle r="86" fill="url(#rSun)"/><ellipse cx="-28" cy="-12" rx="8" ry="11" fill="#7a4a12"/><ellipse cx="28" cy="-12" rx="8" ry="11" fill="#7a4a12"/>'
           '<path d="M-30 18 Q0 46 30 18" fill="none" stroke="#7a4a12" stroke-width="6" stroke-linecap="round"/></g>'
           '<rect id="greysky" width="1920" height="1080" fill="url(#rGrey)" opacity="0"/>'
           '<g id="raincl">' + cloud(0, 260, 130, 1.25, "#9aa6ba", "#7f8ca2") + cloud(1, 860, 90, 1.05, "#a6b1c4", "#8592a8") + cloud(2, 1460, 150, 1.3, "#9aa6ba", "#7f8ca2")
           + cloud(3, 1180, 60, 0.8, "#b0bacb", "#8e9ab0") + cloud(4, 560, 200, 0.7, "#b0bacb", "#8e9ab0") + '</g>'
           '<g id="rainbow" opacity="0">' + "".join(f'<path d="M260 760 A700 640 0 0 1 1660 760" fill="none" stroke="{c}" stroke-width="34" transform="translate(0 {k * 34})"/>'
                                                    for k, c in enumerate(["#ff3b3b", "#ff8a00", "#ffd23a", "#2fb84a", "#1f8fff", "#a259ff"])) + '</g></svg>')
    houses = ""
    for k, (x, w, h, c, roof) in enumerate(((0, 300, 300, "#ffb0a8", "#c63c36"), (320, 260, 360, "#ffe08a", "#5a6a8a"), (600, 320, 280, "#a8e0d8", "#c63c36"),
                                             (940, 280, 340, "#c8b8ff", "#5a6a8a"), (1240, 300, 300, "#ffd0a0", "#c63c36"), (1560, 360, 360, "#b8e8a8", "#5a6a8a"))):
        y = 760 - h
        houses += (f'<g><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/><path d="M{x - 14} {y + 6} L{x + w / 2} {y - 90} L{x + w + 14} {y + 6}z" fill="{roof}"/>'
                   + "".join(f'<rect x="{x + 36 + j * (w - 110) / 2:.0f}" y="{y + 60}" width="56" height="64" rx="8" fill="#fff3c0" stroke="#fff" stroke-width="6"/>' for j in range(3) if x + 36 + j * (w - 110) / 2 + 56 < x + w)
                   + f'<rect x="{x + w / 2 - 30:.0f}" y="{760 - 110}" width="60" height="110" rx="30" fill="#8a5a3a"/></g>')
    far = f'{SVG}{houses}<rect x="0" y="752" width="1920" height="16" fill="#c9c2b8"/></svg>'
    lamp = ('<g transform="translate(140 900)"><rect x="-8" y="-380" width="16" height="380" fill="#3a4a5a"/><path d="M-40 -380 L40 -380 L28 -430 L-28 -430z" fill="#3a4a5a"/>'
            '<rect x="-24" y="-376" width="48" height="40" fill="#ffe9a0"/></g>')
    mailbox = ('<g transform="translate(1790 880)"><rect x="-10" y="-80" width="20" height="80" fill="#5a4a4a"/><path d="M-50 -150 L50 -150 L50 -80 L-50 -80z" fill="#e8322c"/>'
               '<path d="M-50 -150 Q0 -190 50 -150z" fill="#e8322c"/><rect x="-30" y="-130" width="60" height="10" rx="5" fill="#a81c18"/></g>')
    street = ('<rect x="0" y="768" width="1920" height="130" fill="#d8d2c8"/>'
              + "".join(f'<rect x="{x}" y="768" width="4" height="130" fill="#bdb6aa"/>' for x in range(0, 1920, 160))
              + '<rect x="0" y="880" width="1920" height="200" fill="#6ab84a"/>')
    puddles = ""
    for k, (x, y, rx) in enumerate(((1660, 1000, 150), (700, 1040, 120), (300, 990, 90))):
        puddles += (f'<g id="pud{k}" transform="translate({x} {y})"><ellipse rx="{rx}" ry="{rx * 0.22:.0f}" fill="#6aaee0"/>'
                    f'<ellipse cx="{-rx * 0.3:.0f}" cy="-4" rx="{rx * 0.35:.0f}" ry="5" fill="#c8e8ff"/>'
                    f'<ellipse class="prip" rx="{rx * 0.3:.0f}" ry="{rx * 0.07:.0f}" fill="none" stroke="#dff2ff" stroke-width="3"/></g>')
    tufts = "".join(f'<path d="M{x:.0f} {y:.0f} q3 -16 7 0 q4 -20 8 0 q4 -14 7 0" fill="#4a9a34"/>' for x, y in ((r.uniform(0, 1920), r.uniform(895, 1060)) for _ in range(70)))
    mid = f'{SVG}{street}{lamp}{mailbox}{tufts}{puddles}</svg>'
    front = f'{SVG}' + "".join(f'<ellipse cx="{x}" cy="{1062 + r.uniform(-6, 6):.0f}" rx="{r.uniform(26, 44):.0f}" ry="16" fill="#8a8a9a"/>' for x in list(range(40, 300, 90)) + list(range(1640, 1920, 90))) + '</svg>'
    return sky, far, mid, front


def rain_animate(st, D, beat):
    st.tw("#sunrays", {"rotation": 360 * D / 40, "svgOrigin": "0 0", "duration": D, "ease": "none"}, 0)
    for i, dx in enumerate((160, -140, 120, -90, 100)):
        st.tw(f"#cl{i} > g", {"x": dx, "duration": D, "ease": "none"}, 0)
    st.tw(".prip", {"scale": 2.2, "opacity": 0, "transformOrigin": "50% 50%", "duration": 1.4, "repeat": int(D / 1.4), "ease": "power1.out", "stagger": 0.45}, 0)


THEMES = {"playroom": (playroom_layers, playroom_animate), "park": (park_layers, park_animate), "rain": (rain_layers, rain_animate)}
CROPS = {"playroom": "1060 0 607.5 1080", "park": "1250 0 607.5 1080", "rain": "1240 0 607.5 1080"}


def add_to(st, theme, crop=None):
    sky, far, mid, front = THEMES[theme][0]()
    W, H = st.W, st.H
    st.layers = {"sky": _fit(sky, W, H, crop), "far": _fit(far, W, H, crop)}
    st.scenery(f'<div class="abs" style="inset:0;z-index:0">{_fit(mid, W, H, crop)}</div>')
    st.overlay(f'<div class="abs" id="front" style="inset:0;z-index:50;pointer-events:none">{_fit(front, W, H, crop)}</div>')


def animate(st, theme, D, beat):
    THEMES[theme][1](st, D, beat)
