"""10-second approval clip: Mo in the new outlined 2D style, turning between his four views, walking in profile.
    python cartoon/cel_demo.py  -> cartoon3d/celdemo  (then render)
"""
import json, math, os, random, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import cel_mo as cm

INK = cm.INK
OUT = os.path.join(ROOT, "cartoon3d", "celdemo")
D = 10.0
js = []


def tw(sel, props, t, kind="to"):
    js.append(f"tl.{kind}({json.dumps(sel)}, {json.dumps(props)}, {t:.3f});")


def S(fill, w=5):
    return f'fill="{fill}" stroke="{INK}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"'


# ------------------------------------------------------------------ outlined park background
def background():
    r = random.Random(4)
    clouds = "".join(f'<g transform="translate({x} {y}) scale({s})"><g id="cl{i}"><path d="M-110 30 Q-130 -10 -90 -20 Q-80 -60 -30 -50 Q0 -90 50 -60 Q100 -70 110 -20 Q150 -10 130 30z" {S("#fff", 4)}/></g></g>'
                     for i, (x, y, s) in enumerate(((300, 160, 1.0), (980, 110, 0.8), (1580, 190, 1.1))))
    trees = ""
    for i, (x, s) in enumerate(((180, 1.1), (1500, 0.9), (1760, 1.2))):
        trees += (f'<g transform="translate({x} 760) scale({s})"><rect x="-18" y="-60" width="36" height="160" rx="8" {S("#a8743e")}/>'
                  f'<g id="tr{i}"><path d="M0 -330 Q90 -330 110 -250 Q170 -220 140 -150 Q150 -80 70 -70 Q0 -40 -70 -70 Q-150 -80 -140 -150 Q-170 -220 -110 -250 Q-90 -330 0 -330z" {S("#5cbf4a")}/>'
                  f'<path d="M-60 -220 Q-30 -260 10 -250" fill="none" stroke="#8ad870" stroke-width="10" stroke-linecap="round"/></g></g>')
    flowers = ""
    for i in range(16):
        x = r.uniform(60, 1860)
        y = r.uniform(880, 1050)
        c = ["#ff6f91", "#ffd23a", "#ffffff", "#b38cff"][i % 4]
        flowers += (f'<g transform="translate({x:.0f} {y:.0f})"><g class="fl"><path d="M0 0 L0 28" stroke="{INK}" stroke-width="4"/>'
                    + "".join(f'<circle cx="{11 * math.cos(a):.1f}" cy="{11 * math.sin(a):.1f}" r="9" {S(c, 3)}/>' for a in (0, 1.26, 2.51, 3.77, 5.03))
                    + f'<circle r="7" {S("#ffb400", 3)}/></g></g>')
    sun = (f'<g transform="translate(1720 150)"><g id="sunR">' + "".join(f'<path d="M-10 -150 L0 -110 L10 -150z" {S("#ffd84a", 3)} transform="rotate({a})"/>' for a in range(0, 360, 30))
           + f'</g><circle r="90" {S("#ffd84a")}/><circle cx="-30" cy="-12" r="8" fill="{INK}"/><circle cx="30" cy="-12" r="8" fill="{INK}"/>'
           f'<path d="M-30 20 Q0 46 30 20" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/></g>')
    fly = (f'<g id="bfly" transform="translate(-100 420)"><g id="bw"><path d="M0 0 Q-34 -34 -30 -4 Q-30 12 0 6z M0 0 Q34 -34 30 -4 Q30 12 0 6z" {S("#ff7ac6", 3)}/></g>'
           f'<ellipse cx="0" cy="4" rx="4" ry="14" fill="{INK}"/></g>')
    return (f'<svg width="1920" height="1080" viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0">'
            f'<rect width="1920" height="1080" fill="#9fdcff"/>{sun}{clouds}'
            f'<path d="M-20 700 Q300 560 700 660 Q1100 560 1500 650 Q1760 590 1940 640 L1940 1100 L-20 1100z" {S("#a8e070")}/>'
            f'{trees}<path d="M-20 830 Q480 780 960 820 Q1440 780 1940 830 L1940 1100 L-20 1100z" {S("#7ccc52")}/>'
            f'<path d="M700 1100 Q860 950 1000 900 L1080 900 Q1080 990 1240 1100z" {S("#f2d6a0")}/>{flowers}{fly}</svg>')


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in ("hyperframes.json", "package.json"):
        shutil.copy(os.path.join(ROOT, "cartoon3d", "compare2d", f), OUT)
    open(os.path.join(OUT, "meta.json"), "w").write('{"id":"celdemo","name":"celdemo","createdAt":"2026-12-01T04:00:00.000Z"}')
    os.makedirs(os.path.join(OUT, "assets", "fonts"), exist_ok=True)
    shutil.copy(os.path.join(ROOT, "assets", "fonts", "Fredoka.ttf"), os.path.join(OUT, "assets", "fonts", "rounded.ttf"))

    H = 560
    Wd = H * 400 / 640
    x0 = 700
    VIEWS = ("front", "3q", "side", "back")

    def show(v, t, squash=True):
        for w in VIEWS:
            tw(f".mo-v-{w}", {"opacity": 1 if w == v else 0}, t, "set")
        if squash:
            tw("#mo svg", {"scaleX": 0.9, "scaleY": 1.04, "transformOrigin": "50% 100%", "duration": 0.07}, t - 0.07)
            tw("#mo svg", {"scaleX": 1, "scaleY": 1, "duration": 0.18, "ease": "back.out(3)"}, t)

    def rot(v, part, ang, t, dur, ease="sine.inOut"):
        px, py = cm.PIV[v][part]
        tw(f".cm-{v}-{part}", {"rotation": ang, "svgOrigin": f"{px} {py}", "duration": dur, "ease": ease}, t)

    def mouth(v, shape, t):
        tw(f".cm-{v}-m-smile", {"opacity": 1 if shape == "smile" else 0}, t, "set")
        tw(f".cm-{v}-m-open", {"opacity": 1 if shape == "open" else 0}, t, "set")

    def blink(v, t):
        tw(f".cm-{v}-lid", {"scaleY": 1, "transformOrigin": "50% 0%", "duration": 0.06}, t)
        tw(f".cm-{v}-lid", {"scaleY": 0.001, "transformOrigin": "50% 0%", "duration": 0.08}, t + 0.1)

    # breathing idle on the whole time
    tw("#mo svg", {"y": -5, "duration": 0.55, "yoyo": True, "repeat": 17, "ease": "sine.inOut"}, 0)

    # 0.3 - 2.0  front: big wave "Hi!"
    show("front", 0, False)
    rot("front", "arm-l", -110, 0.3, 0.35, "back.out(1.7)")
    rot("front", "fore-l", -40, 0.3, 0.35)
    for i in range(5):
        rot("front", "fore-l", -65 if i % 2 == 0 else -15, 0.65 + i * 0.22, 0.22)
    rot("front", "arm-l", 0, 1.75, 0.3)
    rot("front", "fore-l", 0, 1.75, 0.3)
    mouth("front", "open", 0.4); mouth("front", "smile", 0.75); mouth("front", "open", 1.0); mouth("front", "smile", 1.4)
    rot("front", "head", 6, 0.4, 0.5); rot("front", "head", -4, 0.9, 0.6); rot("front", "head", 0, 1.5, 0.4)
    blink("front", 1.9)

    # 2.1 turn to the side
    show("3q", 2.15)
    show("side", 2.35)

    # 2.45 - 6.0 walk to the right in profile
    t0, t1 = 2.45, 6.0
    tw("#mo", {"x": 600, "duration": t1 - t0, "ease": "none"}, t0)
    step = 0.32
    n = int((t1 - t0) / step)
    for i in range(n):
        t = t0 + i * step
        s = 1 if i % 2 == 0 else -1
        rot("side", "leg-n", -26 * s, t, step)
        rot("side", "leg-f", 26 * s, t, step)
        rot("side", "arm-n", 30 * s, t, step)
        rot("side", "arm-f", -30 * s, t, step)
        rot("side", "fore-n", -14, t, step)
        tw("#mo svg", {"y": -14, "duration": step / 2, "ease": "sine.out"}, t)
        tw("#mo svg", {"y": 0, "duration": step / 2, "ease": "sine.in"}, t + step / 2)
    for prt in ("leg-n", "leg-f", "arm-n", "arm-f", "fore-n"):
        rot("side", prt, 0, t1, 0.2)
    mouth("side", "open", 3.2); mouth("side", "smile", 3.6); mouth("side", "open", 4.6); mouth("side", "smile", 5.0)
    blink("side", 4.0)

    # 6.05 turn back to the front, 6.4 jump for joy
    show("3q", 6.1)
    show("front", 6.3)
    tw("#mo svg", {"scaleY": 0.86, "scaleX": 1.08, "transformOrigin": "50% 100%", "duration": 0.14}, 6.45)
    tw("#mo svg", {"scaleY": 1.06, "scaleX": 0.95, "y": -190, "duration": 0.32, "ease": "power2.out"}, 6.59)
    tw("#mo svg", {"scaleY": 1, "scaleX": 1, "y": 0, "duration": 0.3, "ease": "power2.in"}, 6.91)
    tw("#mo svg", {"scaleY": 0.9, "scaleX": 1.06, "duration": 0.07}, 7.21)
    tw("#mo svg", {"scaleY": 1, "scaleX": 1, "duration": 0.22, "ease": "back.out(3)"}, 7.28)
    rot("front", "arm-r", 150, 6.55, 0.22); rot("front", "arm-l", -150, 6.55, 0.22)
    rot("front", "arm-r", 0, 7.15, 0.3); rot("front", "arm-l", 0, 7.15, 0.3)
    mouth("front", "open", 6.55); mouth("front", "smile", 7.3)

    # 7.6 turn round to look at the butterfly (back view), 8.7 turn back, wave bye
    show("3q", 7.55)
    show("back", 7.75)
    rot("back", "head", -8, 7.9, 0.4)
    rot("back", "arm-r", -60, 8.0, 0.3); rot("back", "fore-r", -40, 8.0, 0.3)
    rot("back", "arm-r", 0, 8.5, 0.25); rot("back", "fore-r", 0, 8.5, 0.25); rot("back", "head", 0, 8.5, 0.2)
    show("3q", 8.75)
    show("front", 8.95)
    for side_, sg in (("r", 1), ("l", -1)):
        rot("front", f"arm-{side_}", 105 * sg, 9.0, 0.25, "back.out(1.6)")
        for i in range(3):
            rot("front", f"fore-{side_}", (55 if i % 2 == 0 else 10) * sg, 9.25 + i * 0.22, 0.22)
    mouth("front", "open", 9.05); mouth("front", "smile", 9.5); mouth("front", "open", 9.6)
    blink("front", 9.75)

    # background life
    for i, dx in enumerate((160, -140, 120)):
        tw(f"#cl{i}", {"x": dx, "duration": D, "ease": "none"}, 0)
    tw("#sunR", {"rotation": 45, "svgOrigin": "0 0", "duration": D, "ease": "none"}, 0)
    for i in range(3):
        tw(f"#tr{i}", {"rotation": 2 if i % 2 else -2, "svgOrigin": "0 -60", "duration": 1.6, "yoyo": True, "repeat": 6, "ease": "sine.inOut"}, 0)
    tw(".fl", {"rotation": 10, "transformOrigin": "50% 100%", "duration": 0.55, "yoyo": True, "repeat": 17, "ease": "sine.inOut", "stagger": 0.05}, 0)
    tw("#bfly", {"x": 2200, "y": -160, "duration": 7, "ease": "sine.inOut"}, 2.5)
    tw("#bw", {"scaleY": 0.3, "transformOrigin": "50% 50%", "duration": 0.1, "yoyo": True, "repeat": 70}, 2.5)
    # title
    tw("#hi", {"scale": 0, "opacity": 1}, 0, "set")
    tw("#hi", {"scale": 1, "duration": 0.5, "ease": "back.out(2.5)"}, 0.35)
    tw("#hi", {"scale": 0, "opacity": 0, "duration": 0.3, "ease": "back.in(2)"}, 2.0)
    tw("#bye", {"scale": 0, "opacity": 1}, 0, "set")
    tw("#bye", {"scale": 1, "duration": 0.5, "ease": "back.out(2.5)"}, 9.05)

    page = f'''<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=1920, height=1080"><title>Mo 2D style</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>@font-face{{font-family:Rounded;src:url(assets/fonts/rounded.ttf);font-weight:300 700}}*{{margin:0;padding:0}}
html,body{{width:1920px;height:1080px;overflow:hidden;background:#9fdcff}}#root{{position:relative;width:1920px;height:1080px;overflow:hidden}}
#mo{{position:absolute;left:{x0 - Wd / 2:.0f}px;top:{945 - H}px;width:{Wd:.0f}px;height:{H}px;z-index:10}}#mo svg{{width:100%;height:100%;overflow:visible}}
.big{{position:absolute;left:0;width:1920px;text-align:center;top:250px;z-index:20;font-family:Rounded,sans-serif;font-weight:700;font-size:150px;color:#fff;
 -webkit-text-stroke:12px #ff6a00;paint-order:stroke fill;opacity:0}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1920" data-height="1080" data-fps="30">
{background()}<div id="mo">{cm.svg()}</div><div class="big" id="hi">Hi, I'm Mo!</div><div class="big" id="bye">Bye-bye!</div></div>
<script>const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
tl.set({{}}, {{}}, {D});
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl;</script></body></html>'''
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(page)
    print("tweens", len(js))


if __name__ == "__main__":
    main()
