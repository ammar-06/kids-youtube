"""Living backyard scene in depth layers, for rig2d.Stage.

  sky   (outside the camera, barely moves):  gradient, smiling sun with turning rays, drifting clouds, birds
  far   (half-speed parallax):               distant hills with little trees and a windmill
  mid   (inside the camera, z 0):            the family house, swaying apple trees, fence, lawn, flower beds
  front (inside the camera, z 50):           big grass tufts and flowers in front of the characters' feet
plus butterflies that flutter around the garden. animate(st, D, beat) adds all the motion.
"""
import math
import random


def _flower(x, y, s, col, cls="fl"):
    petals = "".join(f'<ellipse cx="{9 * math.cos(a):.1f}" cy="{9 * math.sin(a):.1f}" rx="8" ry="6" '
                     f'transform="rotate({math.degrees(a):.0f} {9 * math.cos(a):.1f} {9 * math.sin(a):.1f})" fill="{col}"/>'
                     for a in (0, 1.26, 2.51, 3.77, 5.03))
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g class="{cls}">'
            f'<path d="M0 0 Q-3 22 0 40" stroke="#3f9a32" stroke-width="4" fill="none"/>'
            f'<ellipse cx="7" cy="26" rx="8" ry="4" fill="#4fae3c" transform="rotate(-30 7 26)"/>'
            f'{petals}<circle r="6" fill="#ffb400"/><circle cx="-2" cy="-2" r="2" fill="#fff3b0"/></g></g>')


def sky(seed=3):
    clouds = "".join(
        f'<g id="cl{i}" transform="translate({x} {y}) scale({s})"><g>'
        f'<ellipse cx="0" cy="8" rx="120" ry="34" fill="#e6f4ff"/>'
        f'<ellipse cx="0" cy="0" rx="90" ry="40" fill="#fff"/><ellipse cx="-62" cy="12" rx="60" ry="30" fill="#fff"/>'
        f'<ellipse cx="64" cy="10" rx="64" ry="32" fill="#fff"/><ellipse cx="12" cy="-28" rx="56" ry="38" fill="#fff"/></g></g>'
        for i, (x, y, s) in enumerate(((240, 150, 1.0), (900, 96, 0.8), (1540, 190, 1.05), (1260, 60, 0.55), (560, 60, 0.5))))
    sun = ('<g id="sun" transform="translate(1730 150)">'
           '<g id="sunrays">' + "".join(f'<path d="M-9 -150 L0 -104 L9 -150 Q0 -160 -9 -150z" fill="#ffe36a" transform="rotate({a})"/>' for a in range(0, 360, 30)) + '</g>'
           '<circle r="86" fill="url(#sunG)"/>'
           '<ellipse cx="-28" cy="-12" rx="8" ry="11" fill="#7a4a12"/><ellipse cx="28" cy="-12" rx="8" ry="11" fill="#7a4a12"/>'
           '<circle cx="-25" cy="-16" r="3" fill="#fff"/><circle cx="31" cy="-16" r="3" fill="#fff"/>'
           '<path d="M-30 18 Q0 46 30 18" fill="none" stroke="#7a4a12" stroke-width="6" stroke-linecap="round"/>'
           '<ellipse cx="-50" cy="14" rx="14" ry="9" fill="#ff9a6a" opacity="0.6"/><ellipse cx="50" cy="14" rx="14" ry="9" fill="#ff9a6a" opacity="0.6"/></g>')
    birds = "".join(f'<g id="bird{i}" transform="translate(-120 {y})"><path class="bw" d="M-18 0 Q-9 -10 0 0 Q9 -10 18 0" fill="none" stroke="#3a4a6a" stroke-width="4" stroke-linecap="round"/></g>'
                    for i, y in enumerate((230, 280, 250)))
    return (f'<svg width="1920" height="1080" viewBox="0 0 1920 1080">'
            f'<defs><linearGradient id="skyG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6cc2ff"/><stop offset="0.75" stop-color="#cdeeff"/><stop offset="1" stop-color="#e9f8ff"/></linearGradient>'
            f'<radialGradient id="sunG"><stop offset="0" stop-color="#fff7b0"/><stop offset="0.6" stop-color="#ffd84a"/><stop offset="1" stop-color="#ffb41e"/></radialGradient></defs>'
            f'<rect width="1920" height="1080" fill="url(#skyG)"/>{sun}{clouds}{birds}</svg>')


def far(seed=3):
    r = random.Random(seed + 1)
    trees = "".join(f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-4" y="-8" width="8" height="26" fill="#8a6a44"/>'
                    f'<circle cx="0" cy="-24" r="22" fill="{c}"/></g>'
                    for x, y, s, c in ((r.uniform(40, 1880), r.uniform(640, 690), r.uniform(0.7, 1.2), r.choice(["#5cb84a", "#66c454", "#4fae3f"])) for _ in range(18)))
    mill = ('<g transform="translate(560 600)"><path d="M-16 0 L-10 -110 L10 -110 L16 0z" fill="#fff4e4"/><path d="M-20 -110 L0 -136 L20 -110z" fill="#e8574f"/>'
            '<g id="millblades" transform="translate(0 -108)">' + "".join(f'<rect x="-5" y="-70" width="10" height="70" rx="3" fill="#f6efe2" transform="rotate({a})"/>' for a in (0, 90, 180, 270))
            + '<circle r="7" fill="#c23a35"/></g></g>')
    return (f'<svg width="1920" height="1080" viewBox="0 0 1920 1080">'
            f'<path d="M0 690 Q240 560 520 640 Q820 540 1120 630 Q1420 560 1700 620 Q1820 600 1920 615 L1920 1080 L0 1080z" fill="#b5e48a"/>'
            f'{mill}{trees}'
            f'<path d="M0 760 Q380 680 860 740 Q1380 660 1920 730 L1920 1080 L0 1080z" fill="#a2dc76"/></svg>')


def mid(seed=3):
    r = random.Random(seed)

    def tree(i, x, s):
        return (f'<g transform="translate({x} 870) scale({s})"><path d="M-20 100 Q-14 0 -16 -40 L16 -40 Q14 0 20 100z" fill="#9a6a44"/>'
                f'<path d="M-6 -10 Q-30 -40 -44 -60" stroke="#9a6a44" stroke-width="12" fill="none" stroke-linecap="round"/>'
                f'<g class="treetop" id="tt{i}"><circle cx="0" cy="-130" r="112" fill="#58b846"/><circle cx="-76" cy="-78" r="72" fill="#50ad40"/>'
                f'<circle cx="78" cy="-80" r="76" fill="#62c250"/><circle cx="-24" cy="-182" r="64" fill="#72d05e"/><circle cx="44" cy="-170" r="50" fill="#7ad866"/>'
                f'<circle cx="-40" cy="-150" r="30" fill="#8ae070" opacity="0.6"/>'
                + "".join(f'<circle cx="{ax}" cy="{ay}" r="15" fill="#ff4f55"/><circle cx="{ax - 4}" cy="{ay - 5}" r="4" fill="#fff" opacity="0.6"/>'
                          for ax, ay in ((40, -146), (-54, -104), (64, -64), (-10, -60), (-80, -150)))
                + '</g></g>')
    house = ('<g transform="translate(1400 500)">'
             '<rect x="0" y="130" width="400" height="290" rx="12" fill="#ffe7bd"/><rect x="200" y="130" width="200" height="290" rx="12" fill="#000" opacity="0.05"/>'
             '<path d="M-34 140 L200 -24 L434 140z" fill="#ec5a52"/><path d="M-34 140 L200 -24 L434 140" fill="none" stroke="#c63c36" stroke-width="12" stroke-linejoin="round"/>'
             '<path d="M40 112 L200 0 L360 112" fill="none" stroke="#f47a72" stroke-width="5" opacity="0.6"/>'
             '<rect x="300" y="16" width="44" height="80" fill="#c63c36"/><rect x="294" y="8" width="56" height="16" rx="4" fill="#a83030"/>'
             '<g id="smoke"><circle cx="322" cy="-6" r="14" fill="#fff" opacity="0.8"/><circle cx="334" cy="-30" r="18" fill="#fff" opacity="0.6"/><circle cx="324" cy="-58" r="22" fill="#fff" opacity="0.4"/></g>'
             '<rect x="158" y="262" width="84" height="158" rx="42" fill="#a3623a"/><rect x="166" y="270" width="68" height="150" rx="34" fill="#b8744a"/><circle cx="222" cy="345" r="7" fill="#ffd23a"/>'
             + "".join(f'<rect x="{x}" y="188" width="84" height="84" rx="10" fill="#c4eaff" stroke="#fff" stroke-width="9"/><path d="M{x + 42} 188 v84 M{x} 230 h84" stroke="#fff" stroke-width="6"/>'
                       f'<rect x="{x - 8}" y="276" width="100" height="16" rx="6" fill="#a3623a"/>'
                       + "".join(_flower(x + 10 + k * 22, 270, 0.55, c, "fl") for k, c in enumerate(("#ff6f91", "#ffd23a", "#ff6f91", "#b38cff")))
                       for x in (40, 276))
             + '<path d="M140 420 L260 420 L300 470 L100 470z" fill="#e8d6b8"/></g>')
    fence = "".join(f'<path d="M{x} 905 v-92 l14 -18 l14 18 v92z" fill="#fff8ee"/><path d="M{x + 18} 905 v-92 l-4 -14 l4 4z" fill="#000" opacity="0.05"/>' for x in range(0, 1380, 46))
    fence += '<rect x="0" y="832" width="1380" height="14" rx="4" fill="#fff8ee"/><rect x="0" y="872" width="1380" height="14" rx="4" fill="#fff8ee"/>'
    lawn = ('<path d="M0 880 Q480 860 960 872 Q1440 860 1920 876 L1920 1080 L0 1080z" fill="url(#grassG)"/>'
            '<path d="M380 1080 Q620 960 960 950 Q1300 960 1540 1080z" fill="#8bd66a" opacity="0.55"/>')
    stripes = "".join(f'<path d="M{x:.0f} 1080 L{960 + (x - 960) * 0.35:.0f} 900" stroke="#ffffff" stroke-width="30" opacity="0.06"/>' for x in range(-400, 2400, 160))
    beds = "".join(_flower(x, y, s, c) for x, y, s, c in
                   ((r.uniform(10, 1910), r.uniform(900, 960), r.uniform(0.7, 1.0), r.choice(["#ff6f91", "#ffd23a", "#ffffff", "#b38cff", "#ff9a3a"])) for _ in range(34)))
    tufts = "".join(f'<path d="M{x:.0f} {y:.0f} q3 -16 7 0 q4 -20 8 0 q4 -14 7 0" fill="#4fae3c"/>'
                    for x, y in ((r.uniform(0, 1920), r.uniform(900, 1060)) for _ in range(90)))
    return (f'<svg width="1920" height="1080" viewBox="0 0 1920 1080" style="overflow:visible">'
            f'<defs><linearGradient id="grassG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#92dd60"/><stop offset="1" stop-color="#58b13a"/></linearGradient></defs>'
            f'{house}{tree(0, 150, 1.0)}{tree(1, 1250, 0.78)}{fence}{lawn}{stripes}{tufts}{beds}</svg>')


def front(seed=3):
    r = random.Random(seed + 7)
    big = "".join(_flower(x, 1050 + r.uniform(-14, 10), r.uniform(1.4, 1.9), r.choice(["#ff6f91", "#ffd23a", "#b38cff", "#ff9a3a", "#ffffff"]))
                  for x in list(range(30, 360, 70)) + list(range(1580, 1920, 70)))
    grass = "".join(f'<path d="M{x:.0f} 1085 q6 -46 14 -2 q8 -60 16 0 q8 -40 14 2z" fill="{r.choice(["#4fae3c", "#5cbc48", "#46a234"])}"/>'
                    for x in list(range(-10, 420, 26)) + list(range(1500, 1940, 26)))
    return f'<svg width="1920" height="1080" viewBox="0 0 1920 1080" style="overflow:visible">{grass}{big}</svg>'


def butterflies(n=3):
    out = ""
    cols = [("#ff7ac6", "#ffd1ec"), ("#ffb400", "#fff0a8"), ("#7ab8ff", "#d8ecff")]
    for i in range(n):
        a, b = cols[i % 3]
        out += (f'<div class="abs bfly" id="bf{i}" style="left:0;top:0;width:60px;height:50px;z-index:45">'
                f'<svg viewBox="-30 -25 60 50" width="60" height="50"><g class="bwing">'
                f'<path d="M0 0 Q-26 -26 -24 -4 Q-24 10 0 4z" fill="{a}"/><path d="M0 0 Q26 -26 24 -4 Q24 10 0 4z" fill="{a}"/>'
                f'<path d="M0 2 Q-18 18 -8 20 Q0 18 0 6z" fill="{b}"/><path d="M0 2 Q18 18 8 20 Q0 18 0 6z" fill="{b}"/></g>'
                f'<ellipse cx="0" cy="4" rx="3" ry="11" fill="#4a2e4a"/></svg></div>')
    return out


def _fit(svg, W, H, crop):
    """show a 1920x1080 layer in a W x H frame; crop = viewBox 'x y w h' (cover, centred)"""
    if (W, H) == (1920, 1080) and not crop:
        return svg
    vb = crop or "0 0 1920 1080"
    return svg.replace('<svg width="1920" height="1080" viewBox="0 0 1920 1080"',
                       f'<svg width="{W}" height="{H}" viewBox="{vb}" preserveAspectRatio="xMidYMid slice"', 1)


def add_to(st, seed=3, crop=None):
    W, H = st.W, st.H
    st.layers = {"sky": _fit(sky(seed), W, H, crop), "far": _fit(far(seed), W, H, crop)}
    st.scenery(f'<div class="abs" style="inset:0;z-index:0">{_fit(mid(seed), W, H, crop)}</div>')
    st.overlay(f'<div class="abs" id="front" style="inset:0;z-index:50;pointer-events:none">{_fit(front(seed), W, H, crop)}</div>')
    st.overlay(butterflies(3))


def animate(st, D, beat=0.536, seed=3):
    r = random.Random(seed + 3)
    st.tw("#sunrays", {"rotation": 360 * D / 40, "svgOrigin": "0 0", "duration": D, "ease": "none"}, 0)
    n = int(D / (beat * 2))
    st.tw("#sun", {"scale": 1.06, "svgOrigin": "1730 150", "duration": beat, "yoyo": True, "repeat": n * 2 - 1, "ease": "sine.inOut"}, 0)
    for i, dx in enumerate((260, -200, 180, -120, 140)):
        st.tw(f"#cl{i} > g", {"x": dx, "duration": D, "ease": "none"}, 0)
        st.tw(f"#cl{i} > g", {"y": 6, "duration": 2.4 + i * 0.3, "yoyo": True, "repeat": int(D / (2.4 + i * 0.3)), "ease": "sine.inOut"}, 0)
    st.tw("#millblades", {"rotation": 360 * D / 9, "svgOrigin": "0 0", "duration": D, "ease": "none"}, 0)
    for i in range(2):
        st.tw(f"#tt{i}", {"rotation": 1.6 if i == 0 else -1.6, "svgOrigin": "0 40", "duration": 2.6, "yoyo": True, "repeat": int(D / 2.6), "ease": "sine.inOut"}, 0)
    st.tw(".fl", {"rotation": 7, "transformOrigin": "50% 100%", "duration": beat * 2, "yoyo": True, "repeat": int(D / (beat * 2)), "ease": "sine.inOut", "stagger": 0.05}, 0)
    st.tw("#smoke circle", {"y": -40, "opacity": 0, "scale": 1.6, "duration": 3, "repeat": int(D / 3), "ease": "none", "stagger": 1.0}, 0)
    # birds cross the sky now and then
    t = 6
    k = 0
    while t < D - 8:
        i = k % 3
        y0 = r.uniform(-60, 40)
        st.set(f"#bird{i}", {"x": 0, "y": 0}, t - 0.01)
        st.tw(f"#bird{i}", {"x": 2160, "y": y0, "duration": 9, "ease": "none"}, t)
        st.tw(f"#bird{i} .bw", {"scaleY": 0.3, "svgOrigin": "0 0", "duration": 0.18, "yoyo": True, "repeat": 49, "ease": "sine.inOut"}, t)
        t += r.uniform(11, 17)
        k += 1
    # butterflies: wing flap + wandering path around the garden
    for i in range(3):
        st.tw(f"#bf{i} .bwing", {"scaleX": 0.25, "transformOrigin": "50% 50%", "duration": 0.09, "yoyo": True, "repeat": int(D / 0.09), "ease": "sine.inOut"}, 0)
        W, H = st.W, st.H
        x, y = r.uniform(0.05 * W, 0.95 * W), r.uniform(0.46 * H, 0.83 * H)
        st.set(f"#bf{i}", {"x": x, "y": y}, 0)
        t = 0
        while t < D:
            nx = min(W - 60, max(40, x + r.uniform(-0.22, 0.22) * W))
            ny = min(0.89 * H, max(0.39 * H, y + r.uniform(-0.15, 0.15) * H))
            dur = r.uniform(1.6, 2.6)
            st.tw(f"#bf{i}", {"x": nx, "y": ny, "rotation": max(-25, min(25, (nx - x) / 20)), "duration": dur, "ease": "sine.inOut"}, t)
            x, y = nx, ny
            t += dur
