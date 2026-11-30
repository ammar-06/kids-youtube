"""'Beach Day!' (story video, reggae). 10 shots, 9 animated places.

    python cartoon/beach_day.py [short]
Shots (line numbers of lyrics.txt):
  0  home        0-5   sunrise in the living room; Mo stretches, Zara runs in; beach things drop into the bag; run out
  1  road        6-9   the car drives (scrolling hills/trees/road); Dad drives, kids in the back, Biscuit's ears flap in the wind
  2  beach       10-13 chorus: everyone runs onto the beach, dances, splashes, digs, holds hands; ball bounces past
  3  castle      14-17 close-up: Grandpa and Mo dig and pat; the sandcastle grows tower by tower, flag + sparkle
  4  shore       18-21 Zara and Biscuit at the water's edge; a big wave rolls in, they jump; bubbles, Biscuit chases them
  5  beach       22-25 chorus 2: Mom and Dad play catch with the ball, Grandpa dances, kids splash
  6  under       26-29 under the sea: Mo and Zara swim; fish swims by, crab snaps, octopus waves
  7  van         30-33 ice-cream van: bell rings, Mom hands out pink and blue cones, licks, drips, yummy
  8  sunset      34-37 sunset: shells pop into the bucket one-two-three; family waves goodbye to the sea
  9  night       38-39 night drive home: kids asleep, Zzz, stars, moon
"""
import json, math, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import make_video as mv  # noqa: E402
import scenes_beach as sc  # noqa: E402
import sfx  # noqa: E402
import animals2d  # noqa: E402
from story2d import Story  # noqa: E402
from rig2d import CAST, HUMAN  # noqa: E402

F = os.environ.get("BD_F", os.path.join(ROOT, "videos", "2026-12-01 - Beach Day"))
OUT = os.environ.get("BD_OUT", os.path.join(ROOT, "cartoon3d", "beachday"))
FONT = os.path.join(ROOT, "assets", "fonts", "Fredoka.ttf")
RAIN = ["#ff3b3b", "#ff8a00", "#ffbf00", "#2fb84a", "#1f8fff", "#a259ff"]
HL = {"beach": "#ff8a00", "sun": "#ffb400", "sea": "#1f8fff", "sand": "#d9a058", "splash": "#1f8fff", "whoosh": "#4aa8ff",
      "vroom": "#ff3b3b", "dig": "#a8743e", "pat": "#a8743e", "wave": "#1f8fff", "jump": "#2fb84a", "woof": "#c98a3a",
      "snap": "#ff3b3b", "hello": "#a259ff", "pink": "#ff7ac6", "blue": "#1f8fff", "lick": "#ff7ac6", "yummy": "#ff8a00",
      "one": "#ff3b3b", "two": "#ff8a00", "three": "#2fb84a", "fish": "#ff8a00", "yes": "#2fb84a"}


def main(layout="h", short=False):
    lines = mv.lyric_lines(open(os.path.join(F, "lyrics.txt"), encoding="utf-8").read())
    words = json.load(open(os.path.join(F, "words.json"), encoding="utf-8"))
    song = os.path.join(F, "song.wav")
    D = mv.probe_duration(song)
    T = mv.time_lines(lines, words, D)
    assert len(T) == 40, len(T)
    out = OUT
    if short:
        D = round(min(T[13]["end"] + 2.8, 58.0), 2)
        out = OUT + "_short"
    bj = os.path.join(OUT, "beats", "assets", "song.wav.json")
    beat = 60 / 96
    if os.path.exists(bj):
        bt = [b["time"] for b in json.load(open(bj))["beats"]]
        g = sorted(b - a for a, b in zip(bt, bt[1:]))
        if g:
            beat = g[len(g) // 2]
    rnd = random.Random(5)
    sb = Story(D, layout)
    st = sb.st
    V = layout == "v"
    W, H = st.W, st.H
    sfx_ev = []

    def wt(a, b, *toks):
        res = []
        for ln in T[a:b + 1]:
            for w in ln["words"]:
                tk = mv.tokens(w["w"])
                if tk and (not toks or tk[0] in toks):
                    res.append((tk[0], w["s"]))
        return res

    def words_of(a, b):
        return [w for ln in T[a:b + 1] for w in ln["words"]]

    def cut(i):
        return max(0.0, T[i]["start"] - 0.25)

    end_all = D
    cuts = [0.0, cut(6), cut(10), cut(14), cut(18), cut(22), cut(26), cut(30), cut(34), cut(38), end_all]
    if short:
        cuts = cuts[:4] + [end_all]

    # ---------------- popwords / bursts (screen space, above everything except captions)
    pops = []

    def popword(text, t, col, side=None, hold=0.5, y=None):
        i = len(pops)
        side = side if side is not None else (-1 if i % 2 == 0 else 1)
        if V:
            x, yy = 540 + side * 250, (y or 520) + (i % 2) * 90
        else:
            x, yy = 960 + side * (560 + (i % 3) * 50), (y or 190) + ((i // 2) % 2) * 150
        if len(text) > 8:
            x = W / 2
        pops.append(f'<div class="abs pop" id="pw{i}" style="left:{x:.0f}px;top:{yy:.0f}px;color:{col}">{text}</div>')
        st.set(f"#pw{i}", {"opacity": 1, "scale": 0, "rotation": side * rnd.uniform(6, 14)}, t - 0.02)
        st.tw(f"#pw{i}", {"scale": 1, "duration": 0.22, "ease": "back.out(3)"}, t)
        st.tw(f"#pw{i}", {"scale": 0.2, "opacity": 0, "duration": 0.2, "ease": "power2.in"}, t + hold)

    def burst(sh, x, y, col, t, r=160, n=10, size=26):
        """world-space burst inside a shot"""
        i = sb.n
        sb.n += 1
        sb.raw(sh, "".join(f'<div class="abs dot" id="bd{i}_{k}" style="left:{x - size / 2:.0f}px;top:{y - size / 2:.0f}px;width:{size}px;height:{size}px;background:{col}"></div>' for k in range(n)))
        for k in range(n):
            a = k / n * 2 * math.pi + rnd.uniform(-0.2, 0.2)
            rr = r * rnd.uniform(0.7, 1.1)
            st.set(f"#bd{i}_{k}", {"x": 0, "y": 0, "scale": 1, "opacity": 1}, t - 0.01)
            st.tw(f"#bd{i}_{k}", {"x": math.cos(a) * rr, "y": math.sin(a) * rr, "scale": 0.3, "opacity": 0, "duration": 0.55, "ease": "power2.out"}, t)

    def drop_water(sh, x, y, t, n=12):
        i = sb.n
        sb.n += 1
        sb.raw(sh, "".join(f'<div class="abs drip" id="wd{i}_{k}" style="left:{x - 9:.0f}px;top:{y - 12:.0f}px"></div>' for k in range(n)))
        for k in range(n):
            a = -math.pi / 2 + rnd.uniform(-1.1, 1.1)
            v = rnd.uniform(160, 300)
            st.set(f"#wd{i}_{k}", {"x": 0, "y": 0, "opacity": 1, "scale": rnd.uniform(0.7, 1.3)}, t - 0.01)
            st.tw(f"#wd{i}_{k}", {"x": math.cos(a) * v, "y": math.sin(a) * v * 0.9, "duration": 0.3, "ease": "power2.out"}, t)
            st.tw(f"#wd{i}_{k}", {"y": 60, "opacity": 0, "duration": 0.35, "ease": "power2.in"}, t + 0.3)

    def pfx(k):
        return CAST[k][1]

    def bobs(keys, t0, t1, amp=4):
        for k in keys:
            st.bob(k, t0, t1, beat, amp)
            st.blinks(k, t0, t1)

    def mouths(keys, a, b):
        for k in keys:
            st.sing(k, words_of(a, b))

    # =========================================================== shot 0: home
    sh = sb.shot(cuts[0], cuts[1], *sc.home("h0"), focus=900, trans="iris")
    mo = sb.put(sh, "mo", 760, ground=930)
    za = sb.put(sh, "zara", -300, ground=930)
    bi = sb.put(sh, "biscuit", 1200, ground=930)
    bag = sb.prop(sh, '<svg viewBox="-110 -110 220 220" width="220" height="220" style="overflow:visible"><path d="M-80 -40 Q0 -120 80 -40" fill="none" stroke="#c63c36" stroke-width="14"/>'
                  '<path d="M-100 -40 L100 -40 L86 100 L-86 100z" fill="#ff7a5a"/><path d="M-100 -40 L100 -40 L96 0 L-96 0z" fill="#ff9a7a"/>'
                  '<rect x="-20" y="10" width="40" height="40" rx="8" fill="#ffd23a"/></svg>', 1560, 830, 220, 220, z=25, hidden=False)
    sc.animate_home(st, "h0", cuts[0], cuts[1])
    bobs([mo, bi], 1.0, cuts[1])
    st.blinks(za, 1.0, cuts[1])
    mouths([mo, za], 0, 5)
    # "The sun is up!" Mo stretches up, "pack your bags" Zara runs in
    s, e = T[0]["start"], T[0]["end"]
    for side in ("r", "l"):
        st.point(mo, side, s, -125 if side == "r" else -55, 0.8)
    st.hop(mo, s + 0.3, 50, 0.45)
    for _, t in wt(0, 0, "pack"):
        st.tw(f"#c-{za}", {"x": 1300, "duration": 0.9, "ease": "power2.out"}, t - 0.3)
        st.walk_legs(za, t - 0.3, t + 0.6, 0.18)
        sfx_ev.append(("whoosh", t - 0.2, 0.6))
    for _, t in wt(1, 1, "beach"):
        for k in (mo, za, bi):
            st.hop(k, t - 0.1, 90, 0.5)
        popword("BEACH!", t, HL["beach"])
    # items drop into the bag on their words
    items = {"bucket": sc.bucket_svg(),
             "spade": '<svg viewBox="-40 -100 80 200" width="80" height="200" style="overflow:visible"><rect x="-6" y="-100" width="12" height="120" rx="6" fill="#8a5a3a"/><path d="M-36 20 L36 20 L28 90 Q0 110 -28 90z" fill="#1f8fff"/></svg>',
             "ball": '<svg viewBox="-60 -60 120 120" width="120" height="120" style="overflow:visible"><circle r="56" fill="#fff"/><path d="M0 -56 A56 56 0 0 1 56 0 L0 0z" fill="#ff3b3b"/><path d="M0 56 A56 56 0 0 1 -56 0 L0 0z" fill="#1f8fff"/><path d="M56 0 A56 56 0 0 1 0 56 L0 0z" fill="#ffd23a"/><circle r="12" fill="#fff"/></svg>',
             "hats": '<svg viewBox="-80 -50 160 100" width="160" height="100" style="overflow:visible"><ellipse cx="0" cy="20" rx="78" ry="20" fill="#f2d79a"/><path d="M-40 20 Q-40 -40 0 -40 Q40 -40 40 20z" fill="#f2d79a"/><rect x="-40" y="0" width="80" height="12" fill="#ff5a5f"/></svg>',
             "towels": '<svg viewBox="-70 -50 140 100" width="140" height="100" style="overflow:visible"><rect x="-66" y="-40" width="132" height="80" rx="14" fill="#a259ff"/><rect x="-66" y="-14" width="132" height="14" fill="#fff"/><rect x="-66" y="14" width="132" height="10" fill="#fff"/></svg>'}
    k = 0
    for tok, t in wt(2, 3, *items):
        pid = sb.prop(sh, items[tok], 1560 + (k - 2) * 50, 300, 160, 160, z=24)
        st.set(f"#{pid}", {"opacity": 1, "scale": 0, "y": 0}, t - 0.15)
        st.tw(f"#{pid}", {"scale": 1, "rotation": rnd.uniform(-20, 20), "duration": 0.25, "ease": "back.out(2.5)"}, t - 0.15)
        st.tw(f"#{pid}", {"y": 480, "scale": 0.6, "duration": 0.45, "ease": "power2.in"}, t + 0.35)
        st.set(f"#{pid}", {"opacity": 0}, t + 0.8)
        st.tw(f"#{bag}", {"scaleY": 0.9, "scaleX": 1.08, "transformOrigin": "50% 100%", "duration": 0.08, "yoyo": True, "repeat": 1}, t + 0.78)
        sfx_ev.append(("pop", t, 0.8))
        popword(tok.upper() + "!", t, RAIN[k % 6])
        for kk in (mo, za):
            st.point(kk, "l", t - 0.1, -40, 0.35)
        k += 1
    for tok, t in wt(4, 4, "mo", "zara", "biscuit"):
        kk = {"mo": mo, "zara": za, "biscuit": bi}[tok]
        st.hop(kk, t - 0.1, 110, 0.5)
        sfx_ev.append(("boing", t, 0.6))
    for _, t in wt(5, 5, "jump"):
        for kk in (mo, za, bi):
            st.hop(kk, t - 0.1, 100, 0.5)
    for _, t in wt(5, 5, "go"):
        for kk, dx in ((mo, 1500), (za, 900), (bi, 1100)):
            st.tw(f"#c-{kk}", {"x": f"+={dx}", "duration": 1.1, "ease": "power2.in"}, t - 0.2)
            st.walk_legs(kk, t - 0.2, t + 0.9, 0.16)
        popword("LET'S GO!", t, "#ff3b3b")
        sb.cam(sh, t - 0.2, 1.08, -120, 0, 1.1, "power2.in")
    sb.cam(sh, cuts[0], 1.0, 0, 0, 0.01)
    sb.focus(sh, T[2]["start"], 1420, 0.8)
    sb.focus(sh, T[4]["start"], 1000, 0.8)

    # =========================================================== shot 1: road
    sh = sb.shot(cuts[1], cuts[2], *sc.road("r1"), focus=870, trans="wipe")
    sc.animate_road(st, "r1", cuts[1], cuts[2])
    car_x, car_y = 960, 735       # car centre; 900 x 420 svg (wheels bottom at about y 930)
    cl, ct = car_x - 450, car_y - 210
    dad = sb.put(sh, "dad", cl + 650, ground=ct + 96 + 545, scale=0.94)
    mo1 = sb.put(sh, "mo", cl + 370, ground=ct + 96 + 225, scale=0.74)
    za1 = sb.put(sh, "zara", cl + 470, ground=ct + 96 + 230, scale=0.74)
    people = "".join(sh.parts[-3:])
    del sh.parts[-3:]
    sb.raw(sh, f'<div class="abs" id="carppl" style="left:0;top:0;width:1920px;height:1080px;z-index:20;clip-path:inset(0px 0px {1080 - (ct + 200)}px 0px)">'
               f'<div id="carbob">{people}</div></div>')
    bi1 = sb.put(sh, "biscuit", cl + 150, ground=ct + 250, scale=0.82, z=22)
    car = sb.prop(sh, sc.car_svg("r1"), car_x, car_y, 900, 420, z=30, hidden=False)
    keys1 = [dad, mo1, za1, bi1]
    for kk in keys1:
        st.blinks(kk, cuts[1], cuts[2])
    mouths([mo1, za1, dad], 6, 9)
    nb = int((cuts[2] - cuts[1]) / (beat / 2))
    for sel in (f"#{car}", "#carbob", f"#c-{bi1}"):
        st.tw(sel, {"y": -7, "duration": beat / 2, "yoyo": True, "repeat": nb, "ease": "sine.inOut"}, cuts[1])
    for w_ in (0, 1):
        st.tw(f"#r1wh{w_}", {"rotation": -360 * (cuts[2] - cuts[1]) / 0.6, "svgOrigin": "0 0", "duration": cuts[2] - cuts[1], "ease": "none"}, cuts[1])
    t = cuts[1]
    kf = 0
    while t < cuts[2]:   # Biscuit's ears flap in the wind
        st.rot(bi1, "ear-r", -40 if kf % 2 == 0 else -10, t, 0.12)
        st.rot(bi1, "ear-l", 40 if kf % 2 == 0 else 10, t, 0.12)
        t += 0.12
        kf += 1
    for _, t in wt(6, 6, "vroom"):
        popword("VROOM!", t, HL["vroom"])
        sfx_ev.append(("vroom", t - 0.1, 0.9))
        sb.shake(sh, t, 6)
    for _, t in wt(7, 7, "whoosh"):
        popword("WHOOSH!", t, HL["whoosh"])
        sfx_ev.append(("whoosh", t, 1.0))
        for j in range(6):
            pid = sb.prop(sh, '<div style="width:100%;height:100%;border-radius:10px;background:linear-gradient(90deg,rgba(255,255,255,0),#fff)"></div>',
                          1700, 520 + j * 60, 260, 12, z=40)
            st.set(f"#{pid}", {"opacity": 0.9, "x": 0}, t - 0.05 + j * 0.05)
            st.tw(f"#{pid}", {"x": -1900, "duration": 0.6, "ease": "power1.in"}, t - 0.05 + j * 0.05)
        for kk in (mo1, za1):
            st.tw(f"#c-{kk} .{pfx(kk)}-head", {"rotation": 0, "duration": 0.01}, t)
    for i in (8, 9):
        for _, t in wt(i, i, "are"):
            for kk in (mo1, za1):
                st.tw(f"#c-{kk}", {"y": -36, "duration": 0.15, "yoyo": True, "repeat": 1}, t)
            break
    for _, t in wt(8, 8, "not"):
        for k2, ang in enumerate((-10, 10, -10, 0)):
            st.rot(dad, "head", ang, t - 0.1 + k2 * 0.12, 0.12)
        popword("NOT YET!", t, "#ff6a00")
    for _, t in wt(9, 9, "yes"):
        popword("YES!", t, HL["yes"])
        sfx_ev.append(("honk", t, 0.9))
        for kk in (mo1, za1, bi1):
            st.tw(f"#c-{kk}", {"y": -50, "duration": 0.18, "yoyo": True, "repeat": 3}, t)
        sign = sb.prop(sh, '<svg viewBox="0 0 300 260" width="300" height="260"><rect x="140" y="110" width="20" height="150" fill="#8a5a3a"/>'
                       '<path d="M10 30 L240 30 L290 80 L240 130 L10 130z" fill="#ffd23a" stroke="#c98a1a" stroke-width="8"/>'
                       '<text x="125" y="98" text-anchor="middle" font-family="Rounded,sans-serif" font-weight="700" font-size="56" fill="#c63c36">BEACH</text></svg>',
                       1650, 660, 300, 260, z=15)
        st.set(f"#{sign}", {"opacity": 1, "x": 500}, t - 1.4)
        st.tw(f"#{sign}", {"x": -100, "duration": 1.4, "ease": "power2.out"}, t - 1.4)
    sb.cam(sh, cuts[1], 1.0, 0, 0, 0.01)
    sb.cam(sh, cuts[1] + 0.2, 1.06, 0, 20, cuts[2] - cuts[1] - 0.4)

    if True:
        # =========================================================== shot 2: beach chorus
        sh = sb.shot(cuts[2], cuts[3], *sc.beach("b2"), focus=960, trans="iris")
        sc.animate_beach(st, "b2", cuts[2], cuts[3])
        cast = [("mo", 420), ("zara", 640), ("mom", 860), ("dad", 1100), ("grandpa", 1340), ("biscuit", 1560)] if not V else \
               [("mo", 760), ("zara", 960), ("biscuit", 1160), ("mom", 860), ("dad", 1060)]
        keys2 = {}
        for n, x in cast:
            keys2[n] = sb.put(sh, n, x, ground=980 if n in ("mo", "zara", "biscuit") else 940, z=12 if n in ("mo", "zara", "biscuit") else 10)
        ks = list(keys2.values())
        t0 = cuts[2]
        for j, kk in enumerate(ks):   # run in from the left, one after another
            st.set(f"#c-{kk}", {"x": -1400 - j * 120}, t0)
            st.tw(f"#c-{kk}", {"x": 0, "duration": 1.0 + j * 0.08, "ease": "power2.out"}, t0)
            st.walk_legs(kk, t0, t0 + 1.0 + j * 0.08, 0.16)
            st.blinks(kk, t0, cuts[3])
        mouths(ks, 10, 13)
        dance0 = T[10]["start"] + 0.4
        for j, kk in enumerate(ks):
            st.dance(kk, dance0, T[10]["end"] + 0.2, beat)
        for tok, t in wt(12, 12, "splash", "dig"):
            for kk in ks:
                if tok == "splash":
                    st.hop(kk, t - 0.1, 70, 0.45)
                elif kk.split("_")[0] in ("mo", "zara", "mom", "dad", "grandpa"):
                    st.point(kk, "r", t - 0.15, 100, 0.5)
            popword(tok.upper() + "!", t, HL[tok])
            sfx_ev.append(("splash" if tok == "splash" else "pop", t, 0.8))
        for _, t in wt(13, 13, "hand"):
            for kk in ks:
                st.tw(f"#c-{kk}", {"x": (960 - st.chars[kk]["x"]) * 0.12, "duration": 0.5, "ease": "power2.out"}, t - 0.4)
            break
        for kk in ks:
            st.dance(kk, T[11]["start"] - 0.1, T[11]["end"] + 0.1, beat)
            st.bob(kk, T[13]["start"], cuts[3], beat, 6)
        ball = sb.prop(sh, items["ball"], -100, 700, 120, 120, z=50)
        st.set(f"#{ball}", {"opacity": 1}, t0 + 1.0)
        for j in range(6):
            st.tw(f"#{ball}", {"x": 2100 * (j + 1) / 6, "duration": 0.6, "ease": "none"}, t0 + 1.0 + j * 0.6)
            st.tw(f"#{ball}", {"y": -220, "duration": 0.3, "ease": "power2.out"}, t0 + 1.0 + j * 0.6)
            st.tw(f"#{ball}", {"y": 0, "duration": 0.3, "ease": "power2.in"}, t0 + 1.3 + j * 0.6)
        st.tw(f"#{ball}", {"rotation": 1080, "duration": 3.6, "ease": "none"}, t0 + 1.0)
        sb.cam(sh, cuts[2], 1.15, 0, -30, 0.01)
        sb.cam(sh, cuts[2] + 0.1, 1.0, 0, 0, 2.4, "power2.out")
        sb.cam(sh, T[12]["start"], 1.06, 0, 10, 2.0)

    if not short:
        # =========================================================== shot 3: castle close-up
        sh = sb.shot(cuts[3], cuts[4], *sc.castle("c3"), focus=960, trans="zoom")
        gp = sb.put(sh, "grandpa", 560, ground=1110, scale=1.05)
        mo3 = sb.put(sh, "mo", 1380, ground=1050, scale=1.25)
        sb.raw(sh, f'<div class="abs" style="left:0;top:0;width:1920px;height:1080px;z-index:35">'
                   f'<svg width="1920" height="1080" viewBox="0 0 1920 1080" style="overflow:visible">{sc.castle_stages("c3", 960, 860)}</svg></div>')
        for kk in (gp, mo3):
            st.blinks(kk, cuts[3], cuts[4])
            st.bob(kk, cuts[3] + 0.5, cuts[4], beat, 3)
        mouths([gp, mo3], 14, 17)
        for k5 in range(5):
            st.set(f"#c3cs{k5}", {"scale": 0, "transformOrigin": "50% 100%", "opacity": 1}, cuts[3])
        digs = [t for _, t in wt(14, 14, "dig")]
        for j, t in enumerate(digs):
            for kk in (gp, mo3):
                side = "l" if kk == gp else "r"
                st.point(kk, side, t - 0.2, 70 if side == "l" else 110, 0.12, 0.15)
            burst(sh, 960 + (j - 1) * 60, 880, "#e8b878", t, 120, 8, 22)
            sfx_ev.append(("pop", t, 0.5))
            popword("DIG!", t, HL["dig"])
        if digs:
            st.tw("#c3cs0", {"scale": 1, "duration": 0.4, "ease": "back.out(2)"}, digs[0])
        pats = [t for _, t in wt(15, 15, "pat")]
        for t in pats:
            for kk in (gp, mo3):
                st.clap(kk, t - 0.3, [t])
            st.tw("#c3cs0", {"scaleY": 0.94, "duration": 0.06, "yoyo": True, "repeat": 1}, t)
            sfx_ev.append(("tick", t, 0.8))
            popword("PAT!", t, HL["pat"])
        th = [t for _, t in wt(16, 16, "tower")]
        if pats:
            st.tw("#c3cs1", {"scale": 1, "duration": 0.45, "ease": "back.out(2.2)"}, pats[-1] + 0.3)
        for j, t in enumerate(th[:2]):
            st.tw(f"#c3cs{2 + j}", {"scale": 1, "duration": 0.45, "ease": "back.out(2.2)"}, t)
            burst(sh, 960 + (-230 if j == 0 else 230), 760, "#ffd23a", t + 0.2, 140, 8)
            sfx_ev.append(("boing", t, 0.6))
            st.point(gp if j == 0 else mo3, "r" if j == 0 else "l", t - 0.15, 0 if j == 0 else 180, 0.5)
        for _, t in wt(17, 17, "biggest"):
            st.tw("#c3cs4", {"scale": 1, "duration": 0.5, "ease": "back.out(3)"}, t)
            burst(sh, 960, 520, "#ff3b3b", t + 0.3, 260, 14)
            sfx_ev.append(("sparkle", t, 1.0))
            popword("WOW!", t, "#ff3b3b", hold=0.8)
            for kk in (gp, mo3):
                st.hop(kk, t + 0.3, 60, 0.5)
            sb.cam(sh, t, 1.12, 0, 30, 1.2)
        sb.cam(sh, cuts[3], 1.0, 0, 0, 0.01)
        sb.focus(sh, cuts[3], 760, 0.01)
        sb.focus(sh, T[16]["start"], 960, 0.6)

        # =========================================================== shot 4: shore + big wave
        sh = sb.shot(cuts[4], cuts[5], *sc.shore("s4"), focus=960, trans="slide")
        sc.animate_shore(st, "s4", cuts[4], cuts[5])
        za4 = sb.put(sh, "zara", 760, ground=1000, scale=1.2)
        bi4 = sb.put(sh, "biscuit", 1160, ground=1000, scale=1.25)
        for kk in (za4, bi4):
            st.blinks(kk, cuts[4], cuts[5])
        mouths([za4], 18, 21)
        mouths([bi4], 20, 21)
        wave = sb.prop(sh, sc.big_wave("s4"), 2600, 860, 1300, 520, z=45)
        for _, t in wt(18, 18, "wave"):
            st.set(f"#{wave}", {"opacity": 1, "x": 0}, t - 0.6)
            st.tw(f"#{wave}", {"x": -1800, "duration": 1.7, "ease": "power1.in"}, t - 0.4)
            st.set(f"#{wave}", {"opacity": 0}, t + 1.35)
            for kk in (za4, bi4):
                st.look(kk, t - 0.6, -9, 0.3)
                st.look(kk, t + 1.3, 0, 0.3)
            st.point(za4, "l", t - 0.4, -10, 0.8)
            popword("WAVE!", t, HL["wave"])
        for _, t in wt(18, 18, "whoosh"):
            sfx_ev.append(("whoosh", t - 0.2, 1.0))
            for kk in (za4, bi4):
                st.hop(kk, t - 0.1, 140, 0.6)
            drop_water(sh, 960, 900, t + 0.3, 16)
            sfx_ev.append(("splash", t + 0.35, 0.9))
        for tok, t in wt(19, 19, "jump", "splash"):
            for kk in (za4, bi4):
                st.hop(kk, t - 0.15, 120, 0.5)
            if tok == "splash":
                drop_water(sh, 760, 960, t + 0.3, 12)
                drop_water(sh, 1160, 960, t + 0.3, 12)
                sfx_ev.append(("splash", t + 0.3, 1.0))
            popword(tok.upper() + "!", t, HL[tok])
        bubs = []
        for j in range(7):
            pid = sb.prop(sh, '<div style="width:100%;height:100%;border-radius:50%;border:4px solid #fff;background:radial-gradient(circle at 35% 35%,rgba(255,255,255,.8),rgba(200,240,255,.15) 60%)"></div>',
                          1300 + j * 70, 820 - (j % 3) * 60, 50 + (j % 3) * 18, 50 + (j % 3) * 18, z=40)
            bubs.append(pid)
        s20 = T[20]["start"]
        for j, pid in enumerate(bubs):
            st.set(f"#{pid}", {"opacity": 1, "scale": 0}, s20 - 0.3 + j * 0.08)
            st.tw(f"#{pid}", {"scale": 1, "duration": 0.3, "ease": "back.out(2)"}, s20 - 0.3 + j * 0.08)
            st.tw(f"#{pid}", {"y": -320 - j * 30, "x": (j - 3) * 60, "duration": 3.0, "ease": "sine.inOut"}, s20)
            st.tw(f"#{pid}", {"scale": 1.6, "opacity": 0, "duration": 0.15}, T[21]["end"] - 0.2 + j * 0.07)
        for k2, dx in enumerate((220, -180, 260, -120)):   # Biscuit chases the bubbles
            st.tw(f"#c-{bi4}", {"x": dx, "duration": 0.55, "ease": "sine.inOut"}, s20 + k2 * 0.55)
            st.walk_legs(bi4, s20 + k2 * 0.55, s20 + (k2 + 1) * 0.55, 0.14)
        st.tw(f"#c-{bi4}", {"x": 0, "duration": 0.4}, T[21]["end"])
        st.wag(bi4, s20, T[21]["end"] + 0.5, 0.12)
        for tok, t in wt(21, 21, "woof", "splash"):
            if tok == "woof":
                st.mouth(bi4, "wide", t)
                st.mouth(bi4, "smile", t + 0.25)
                sfx_ev.append(("woof", t, 0.9))
                popword("WOOF!", t, HL["woof"])
            else:
                st.hop(bi4, t - 0.1, 80, 0.4)
                drop_water(sh, 1160 + st.chars[bi4]["x"] - 1160, 960, t + 0.2, 8)
                sfx_ev.append(("splash", t + 0.2, 0.7))
        sb.cam(sh, cuts[4], 1.0, 0, 0, 0.01)
        sb.cam(sh, T[19]["start"], 1.08, 0, 30, 0.8)
        sb.cam(sh, T[20]["start"], 1.0, -60, 0, 1.2)

        # =========================================================== shot 5: beach chorus 2 (catch)
        sh = sb.shot(cuts[5], cuts[6], *sc.beach("b5"), focus=960, trans="bars")
        sc.animate_beach(st, "b5", cuts[5], cuts[6])
        mm = sb.put(sh, "mom", 420, ground=960)
        dd = sb.put(sh, "dad", 1500, ground=960)
        gp5 = sb.put(sh, "grandpa", 960, ground=900, z=8)
        mo5 = sb.put(sh, "mo", 760, ground=1010, z=14)
        za5 = sb.put(sh, "zara", 1170, ground=1010, z=14)
        bi5 = sb.put(sh, "biscuit", 1700, ground=1020, z=14)
        k5 = [mm, dd, gp5, mo5, za5, bi5]
        for kk in k5:
            st.blinks(kk, cuts[5], cuts[6])
        mouths(k5, 22, 25)
        st.dance(gp5, cuts[5] + 0.3, cuts[6] - 0.3, beat)
        for kk in (mo5, za5, bi5):
            st.bob(kk, cuts[5], cuts[6], beat, 8)
        ball5 = sb.prop(sh, items["ball"], 520, 520, 110, 110, z=50)
        st.set(f"#{ball5}", {"opacity": 1}, cuts[5])
        throw_t = cuts[5] + 0.5
        side = 1
        while throw_t < cuts[6] - 1.2:   # Mom and Dad toss the ball in big arcs over the kids
            thrower, catcher = (mm, dd) if side == 1 else (dd, mm)
            st.point(thrower, "r" if side == 1 else "l", throw_t - 0.2, -60 if side == 1 else -120, 0.2, 0.15)
            st.tw(f"#{ball5}", {"x": 0 if side == -1 else 880, "duration": 1.1, "ease": "none"}, throw_t)
            st.tw(f"#{ball5}", {"y": -300, "duration": 0.55, "ease": "power2.out"}, throw_t)
            st.tw(f"#{ball5}", {"y": 0, "duration": 0.55, "ease": "power2.in"}, throw_t + 0.55)
            st.tw(f"#{ball5}", {"rotation": f"+={360 * side}", "duration": 1.1, "ease": "none"}, throw_t)
            st.hands_to(catcher, throw_t + 0.7, 0.3, st.clap_pts(catcher, "high" if False else "mid", False))
            st.arms_rest(catcher, throw_t + 1.3, 0.3)
            for kk in (mo5, za5):
                st.look(kk, throw_t, 8 * side, 0.6)
            sfx_ev.append(("pop", throw_t + 1.1, 0.5))
            side = -side
            throw_t += 1.6
        for tok, t in wt(24, 24, "splash", "dig"):
            for kk in (mo5, za5, bi5):
                st.hop(kk, t - 0.1, 80, 0.45)
            drop_water(sh, 960, 980, t + 0.25, 10) if tok == "splash" else burst(sh, 960, 980, "#e8b878", t, 120, 8)
            popword(tok.upper() + "!", t, HL[tok])
            sfx_ev.append(("splash" if tok == "splash" else "pop", t, 0.7))
        sb.cam(sh, cuts[5], 1.0, 0, 0, 0.01)
        sb.cam(sh, cuts[5] + 0.2, 1.08, 0, 30, (cuts[6] - cuts[5]) * 0.8)
        sb.focus(sh, cuts[5], 960, 0.01)

        # =========================================================== shot 6: under the sea
        sh = sb.shot(cuts[6], cuts[7], *sc.under("u6"), focus=960, trans="swirl")
        sc.animate_under(st, "u6", cuts[6], cuts[7])
        mo6 = sb.put(sh, "mo", 700, ground=760, scale=1.0, z=20)
        za6 = sb.put(sh, "zara", 1180, ground=700, scale=1.0, z=20)
        for kk, ph in ((mo6, 0), (za6, 1)):
            st.blinks(kk, cuts[6], cuts[7])
            n6 = int((cuts[7] - cuts[6]) / 1.2)
            st.tw(f"#c-{kk} svg", {"y": -30, "rotation": 6 if ph else -6, "transformOrigin": "50% 50%", "duration": 1.2, "yoyo": True,
                                    "repeat": n6, "ease": "sine.inOut"}, cuts[6] + ph * 0.5)
            t = cuts[6]
            j = 0
            while t < cuts[7]:   # swim strokes: arms sweep, legs kick
                s_ = 1 if j % 2 == 0 else -1
                st.rot(kk, "arm-r", 60 * s_ + 40, t, 0.6)
                st.rot(kk, "arm-l", -60 * s_ - 40, t, 0.6)
                st.rot(kk, "leg-r", 14 * s_, t, 0.3)
                st.rot(kk, "leg-l", -14 * s_, t, 0.3)
                t += 0.6
                j += 1
        st.tw(f"#c-{mo6}", {"x": 180, "duration": cuts[7] - cuts[6], "ease": "sine.inOut"}, cuts[6])
        st.tw(f"#c-{za6}", {"x": -160, "duration": cuts[7] - cuts[6], "ease": "sine.inOut"}, cuts[6])
        mouths([mo6, za6], 26, 29)
        for j in range(8):   # bubbles from the kids
            for kk, bx in ((mo6, 700), (za6, 1180)):
                pid = sb.prop(sh, '<div style="width:100%;height:100%;border-radius:50%;border:3px solid #fff"></div>', bx, 420, 22, 22, z=25)
                st.set(f"#{pid}", {"opacity": 0.9, "y": 0, "x": 0}, cuts[6] + j * 0.9)
                st.tw(f"#{pid}", {"y": -420, "x": rnd.uniform(-40, 40), "opacity": 0, "duration": 2.2, "ease": "none"}, cuts[6] + j * 0.9)
        for _, t in wt(26, 26, "down"):
            sb.cam(sh, t - 0.2, 1.06, 0, 40, 0.5)
            break
        fishes = [(sc.fish_svg("#ff8a00", "#fff"), 520), (sc.fish_svg("#ffd23a", "#1f8fff"), 300), (sc.fish_svg("#ff7ac6", "#fff"), 620)]
        fids = [sb.prop(sh, svg, 2100, y, 180, 120, z=30) for svg, y in fishes]
        for _, t in wt(27, 27, "fish"):
            for j, fid in enumerate(fids):
                st.set(f"#{fid}", {"opacity": 1, "x": 0, "scaleX": -1}, t - 0.8 + j * 0.3)
                st.tw(f"#{fid}", {"x": -2400, "duration": 4.0 - j * 0.4, "ease": "none"}, t - 0.8 + j * 0.3)
                st.tw(f"#{fid}", {"y": -30, "duration": 0.5, "yoyo": True, "repeat": 7, "ease": "sine.inOut"}, t - 0.8 + j * 0.3)
            popword("FISH!", t, HL["fish"])
        for _, t in wt(27, 27, "hello"):
            for kk in (mo6, za6):
                st.wave(kk, t - 0.2, 1.2)
            sfx_ev.append(("bubble", t, 0.8))
        crab = sb.prop(sh, sc.crab_svg(), 1450, 980, 220, 160, z=30)
        for _, t in wt(28, 28, "crab"):
            st.set(f"#{crab}", {"opacity": 1, "y": 160}, t - 0.4)
            st.tw(f"#{crab}", {"y": 0, "duration": 0.4, "ease": "back.out(2)"}, t - 0.4)
            st.tw(f"#{crab}", {"x": -120, "duration": 0.5, "yoyo": True, "repeat": 5, "ease": "sine.inOut"}, t)
        for _, t in wt(28, 28, "snap"):
            st.tw(f"#{crab} .clawL", {"rotation": -25, "svgOrigin": "-50 -10", "duration": 0.08, "yoyo": True, "repeat": 1}, t - 0.05)
            st.tw(f"#{crab} .clawR", {"rotation": 25, "svgOrigin": "50 -10", "duration": 0.08, "yoyo": True, "repeat": 1}, t - 0.05)
            sfx_ev.append(("snap", t, 1.0))
            popword("SNAP!", t, HL["snap"])
        octo = sb.prop(sh, sc.octopus_svg(), 400, 800, 260, 310, z=28)
        for _, t in wt(29, 29, "octopus"):
            st.set(f"#{octo}", {"opacity": 1, "y": 500}, t - 0.6)
            st.tw(f"#{octo}", {"y": 0, "duration": 0.8, "ease": "back.out(1.5)"}, t - 0.6)
            for a in range(6):
                st.tw(f"#{octo} .oarm{a}", {"rotation": 14 if a % 2 else -14, "svgOrigin": f"{-48 + a * 24} 30", "duration": 0.3, "yoyo": True, "repeat": 9}, t)
            popword("OCTOPUS!", t, HL["hello"])
        for _, t in wt(29, 29, "hello"):
            st.tw(f"#{octo}", {"rotation": -10, "duration": 0.2, "yoyo": True, "repeat": 3}, t)
            sfx_ev.append(("bubble", t, 0.7))
        sb.cam(sh, cuts[6], 1.0, 0, 0, 0.01)
        sb.cam(sh, T[28]["start"], 1.0, -80, 0, 1.4)
        sb.focus(sh, T[27]["start"], 960, 0.5)

        # =========================================================== shot 7: ice-cream van
        sh = sb.shot(cuts[7], cuts[8], *sc.van("v7"), focus=900, trans="iris")
        sc.animate_van(st, "v7", cuts[7], cuts[8])
        mm7 = sb.put(sh, "mom", 1290, ground=1000, z=26)
        za7 = sb.put(sh, "zara", 520, ground=1010, scale=1.15, z=27)
        mo7 = sb.put(sh, "mo", 820, ground=1010, scale=1.15, z=27)
        for kk in (mm7, za7, mo7):
            st.blinks(kk, cuts[7], cuts[8])
        mouths([za7, mo7], 30, 33)
        mouths([mm7], 31, 31)
        for _, t in wt(30, 30, "ding"):
            st.tw("#v7bell", {"rotation": 25, "svgOrigin": "0 -44", "duration": 0.1, "yoyo": True, "repeat": 7}, t)
            sfx_ev.append(("ding", t, 0.9))
            sfx_ev.append(("ding", t + 0.35, 0.7))
            popword("DING-A-LING!", t, "#ff7ac6")
            for kk in (za7, mo7):
                st.hop(kk, t + 0.1, 70, 0.45)
                st.look(kk, t, 8, 0.3)
        cones = {}
        for tok, kk, col in (("pink", za7, "#ff9ad0"), ("blue", mo7, "#8ad0ff")):
            for _, t in wt(31, 31, tok):
                hx, hy = sb.hand_xy(kk, "l", ground=1010)
                hx2, hy2 = sb.hand_xy(mm7, "r", ground=1000)
                cid = sb.prop(sh, sc.cone_svg(col), hx2, hy2 - 60, 120, 200, z=40)
                cones[tok] = (cid, kk)
                st.point(mm7, "r", t - 0.35, 200, 0.3, 0.2)
                st.set(f"#{cid}", {"opacity": 1, "x": 0, "y": 0}, t - 0.2)
                st.tw(f"#{cid}", {"x": hx - hx2, "duration": 0.6, "ease": "power1.inOut"}, t - 0.1)
                st.tw(f"#{cid}", {"y": -140, "duration": 0.3, "ease": "power2.out"}, t - 0.1)
                st.tw(f"#{cid}", {"y": hy - hy2 + 10, "duration": 0.3, "ease": "power2.in"}, t + 0.2)
                st.point(kk, "l", t + 0.2, -30, cuts[8] - t - 0.8, 0.25)
                popword(tok.upper() + "!", t, HL[tok])
                sfx_ev.append(("pop", t + 0.5, 0.6))
        for _, t in wt(32, 32, "lick"):
            for kk in (za7, mo7):
                st.nod(kk, t - 0.1, 10, 0.4)
            popword("LICK!", t, HL["lick"])
        for _, t in wt(32, 32, "dripping"):
            for tok, (cid, kk) in cones.items():
                hx, hy = sb.hand_xy(kk, "l", ground=1010)
                for j in range(3):
                    did = sb.prop(sh, f'<div style="width:100%;height:100%;border-radius:50% 50% 50% 50%/60% 60% 40% 40%;background:{"#ff9ad0" if tok == "pink" else "#8ad0ff"}"></div>',
                                  hx + (j - 1) * 12, hy - 40, 16, 22, z=41)
                    st.set(f"#{did}", {"opacity": 1, "y": 0}, t + j * 0.25)
                    st.tw(f"#{did}", {"y": 300, "duration": 0.6, "ease": "power2.in"}, t + j * 0.25)
                    st.set(f"#{did}", {"opacity": 0}, t + j * 0.25 + 0.6)
            for kk in (za7, mo7):
                st.mouth(kk, "o", t)
                st.tw(f"#c-{kk} .{pfx(kk)}-pupils", {"y": 7, "duration": 0.2}, t)
                st.tw(f"#c-{kk} .{pfx(kk)}-pupils", {"y": 0, "duration": 0.2}, t + 1.0)
            popword("OH NO!", t, "#ff3b3b")
            sfx_ev.append(("bubble", t + 0.3, 0.5))
        for _, t in wt(33, 33, "yummy"):
            for kk in (za7, mo7):
                st.hop(kk, t, 80, 0.45)
            popword("YUMMY!", t, HL["yummy"])
            break
        sb.cam(sh, cuts[7], 1.0, 0, 0, 0.01)
        sb.cam(sh, T[31]["start"], 1.08, 120, 20, 0.8)
        sb.cam(sh, T[32]["start"], 1.14, 260, 40, 0.8)
        sb.focus(sh, T[30]["start"], 1200, 0.01)
        sb.focus(sh, T[31]["start"] + 0.6, 700, 0.8)

        # =========================================================== shot 8: sunset
        sh = sb.shot(cuts[8], cuts[9], *sc.sunset("n8"), focus=960, trans="wipe")
        sc.animate_sunset(st, "n8", cuts[8], cuts[9])
        cast8 = [("grandpa", 360), ("mom", 620), ("mo", 840), ("zara", 1080), ("dad", 1320), ("biscuit", 1560)]
        k8 = [sb.put(sh, n, x, ground=1000 if n in ("mo", "zara", "biscuit") else 960, z=12 if n in ("mo", "zara", "biscuit") else 10) for n, x in cast8]
        sb.raw(sh, '<div class="abs" style="left:0;top:0;width:1920px;height:1080px;z-index:55;background:linear-gradient(rgba(255,120,70,.18),rgba(160,60,140,.22));mix-blend-mode:multiply;pointer-events:none"></div>')
        for kk in k8:
            st.blinks(kk, cuts[8], cuts[9])
            st.bob(kk, cuts[8], cuts[9], beat * 2, 3)
        mouths(k8, 34, 37)
        bucket = sb.prop(sh, sc.bucket_svg(), 960, 980, 150, 150, z=30, hidden=False)
        for j, (tok, t) in enumerate(wt(35, 35, "one", "two", "three", "1", "2", "3")):
            sid = sb.prop(sh, sc.shell_svg(["#ffb0c0", "#ffd0a0", "#c8b0ff"][j % 3]), 960 + (j - 1) * 260, 1060, 90, 90, z=31)
            st.set(f"#{sid}", {"opacity": 1, "y": 0, "x": 0, "scale": 0}, t - 0.3)
            st.tw(f"#{sid}", {"scale": 1, "duration": 0.2, "ease": "back.out(2)"}, t - 0.3)
            st.tw(f"#{sid}", {"x": -(j - 1) * 260, "duration": 0.5, "ease": "power1.inOut"}, t - 0.1)
            st.tw(f"#{sid}", {"y": -200, "duration": 0.25, "ease": "power2.out"}, t - 0.1)
            st.tw(f"#{sid}", {"y": -70, "scale": 0.6, "duration": 0.25, "ease": "power2.in"}, t + 0.15)
            st.set(f"#{sid}", {"opacity": 0}, t + 0.42)
            st.tw(f"#{bucket}", {"scaleY": 0.9, "transformOrigin": "50% 100%", "duration": 0.07, "yoyo": True, "repeat": 1}, t + 0.4)
            popword(str(j + 1), t, RAIN[j * 2])
            sfx_ev.append(("pop", t + 0.4, 0.7))
        for kk in k8:
            if kk.split("_")[0] != "biscuit":
                st.wave(kk, T[36]["start"] - 0.2, T[37]["end"] - T[36]["start"] + 0.4, "l" if kk.split("_")[0] == "grandpa" else "r")
        st.wag(k8[-1], T[36]["start"], T[37]["end"])
        for _, t in wt(37, 37, "bye"):
            popword("BYE-BYE, BEACH!", t, "#ff5a8a", hold=1.0)
            break
        sb.cam(sh, cuts[8], 1.12, 0, -20, 0.01)
        sb.cam(sh, cuts[8] + 0.1, 1.0, 0, 0, cuts[9] - cuts[8] - 0.2, "sine.inOut")

        # =========================================================== shot 9: night drive home
        sh = sb.shot(cuts[9], cuts[10], *sc.road("r9", night=True), focus=960, trans="iris")
        sc.animate_road(st, "r9", cuts[9], cuts[10], speed=0.6, night=True)
        dad9 = sb.put(sh, "dad", cl + 650, ground=ct + 96 + 545, scale=0.94)
        mo9 = sb.put(sh, "mo", cl + 370, ground=ct + 96 + 225, scale=0.74)
        za9 = sb.put(sh, "zara", cl + 470, ground=ct + 96 + 230, scale=0.74)
        ppl = "".join(sh.parts[-3:])
        del sh.parts[-3:]
        sb.raw(sh, f'<div class="abs" style="left:0;top:0;width:1920px;height:1080px;z-index:20;clip-path:inset(0px 0px {1080 - (ct + 200)}px 0px);filter:brightness(.7)">'
                   f'<div id="carbob9">{ppl}</div></div>')
        car9 = sb.prop(sh, sc.car_svg("r9", night=True), car_x, car_y, 900, 420, z=30, hidden=False)
        for w_ in (0, 1):
            st.tw(f"#r9wh{w_}", {"rotation": -360 * (cuts[10] - cuts[9]) / 1.0, "svgOrigin": "0 0", "duration": cuts[10] - cuts[9], "ease": "none"}, cuts[9])
        st.tw(f"#{car9}, #carbob9", {"y": -4, "duration": beat, "yoyo": True, "repeat": int((cuts[10] - cuts[9]) / beat), "ease": "sine.inOut"}, cuts[9])
        for kk in (mo9, za9):   # asleep: eyes closed, heads tilted
            st.set(f"#c-{kk} .{pfx(kk)}-lid", {"scaleY": 1, "transformOrigin": "50% 0%"}, cuts[9])
            st.rot(kk, "head", 10 if kk == mo9 else -10, cuts[9], 0.01)
        st.blinks(dad9, cuts[9], cuts[10])
        mouths([dad9], 38, 39)
        for j in range(6):
            zid = sb.prop(sh, '<div style="font-family:Rounded,sans-serif;font-weight:700;font-size:56px;color:#fff;text-shadow:0 0 12px #a8c8ff">Z</div>',
                          cl + 420 + (j % 2) * 40, ct + 90, 60, 60, z=35)
            st.set(f"#{zid}", {"opacity": 0, "y": 0, "x": 0, "scale": 0.6}, cuts[9])
            st.tw(f"#{zid}", {"opacity": 1, "y": -260, "x": 60 + j * 10, "scale": 1.4, "duration": 2.2, "ease": "sine.out"}, cuts[9] + 0.3 + j * 0.6)
            st.tw(f"#{zid}", {"opacity": 0, "duration": 0.5}, cuts[9] + 2.0 + j * 0.6)
        sfx_ev.append(("zzz", cuts[9] + 0.5, 0.5))
        sb.cam(sh, cuts[9], 1.0, 0, 0, 0.01)
        sb.cam(sh, cuts[9] + 0.2, 1.9, 60, 60, 2.5, "power2.inOut")   # push in on the sleeping kids
        sb.focus(sh, cuts[9], 900, 0.01)

    # ---------------- title, end card, confetti, captions (screen space)
    letters, j = "", 0
    for ch in "Beach Day!":
        if ch == " ":
            letters += "<span>&nbsp;</span>"
        else:
            letters += f'<span style="-webkit-text-stroke-color:{RAIN[j % 6]}">{ch}</span>'
            j += 1
    sb.ui_html(f'<div class="abs" id="title"><div>{letters}</div></div>')
    st.set("#title span", {"y": -420, "opacity": 0}, 0)
    st.tw("#title span", {"y": 0, "opacity": 1, "duration": 0.75, "ease": "bounce.out", "stagger": 0.05}, 0.2)
    st.tw("#title", {"scale": 0.2, "opacity": 0, "duration": 0.4, "ease": "back.in(1.6)"}, max(2.6, T[1]["start"] - 0.4))
    st.set("#fade", {"opacity": 1}, 0)
    st.tw("#fade", {"opacity": 0, "duration": 0.5}, 0.05)
    end_card = D - 2.6 if short else min(D - 3.0, T[-1]["end"] + 0.8)
    if short:
        sb.ui_html('<div class="abs" id="bye">Watch the<br>full song!</div>')
    else:
        sb.ui_html('<div class="abs" id="bye">Bye bye, friends!</div>')
    st.set("#bye", {"scale": 0, "opacity": 1}, 0)
    st.tw("#bye", {"scale": 1, "duration": 0.6, "ease": "back.out(2)"}, end_card)
    for i in range(44):
        sb.ui_html(f'<div class="abs confetti" id="cf{i}" style="background:{RAIN[i % 6]};left:{rnd.randint(40, W - 40)}px"></div>')
        st.tw(f"#cf{i}", {"y": H + 170, "rotation": rnd.randint(200, 720), "x": rnd.randint(-120, 120), "duration": rnd.uniform(2.4, 3.6), "ease": "none"},
              end_card - 0.1 + rnd.uniform(0, 1.2))
    st.tw("#fade", {"opacity": 1, "duration": 0.6 if short else 0.9}, D - (0.6 if short else 1.0))
    if short:
        st.tw(".cap", {"opacity": 0, "duration": 0.2}, end_card - 0.2)
    for i, ln in enumerate(T):
        if ln["start"] > end_card - 0.4:
            break
        ws = "".join(f'<span class="w" id="w{i}_{k}">{w}</span> ' for k, w in enumerate(ln["line"].split()))
        sb.ui_html(f'<div class="abs cap" id="cap{i}"><div class="pill">{ws}</div></div>')
        s = ln["start"] - 0.25
        nxt = T[i + 1]["start"] - 0.25 if i + 1 < len(T) else ln["end"] + 1.5
        e = min(nxt, ln["end"] + 1.2)
        st.set(f"#cap{i}", {"opacity": 0}, 0)
        st.tw(f"#cap{i}", {"opacity": 1, "duration": 0.2}, s)
        st.tw(f"#cap{i}", {"opacity": 0, "duration": 0.15}, e - 0.15)
        k = 0
        for jj, w in enumerate(ln["line"].split()):
            tk = mv.tokens(w)
            if not tk:
                continue
            ws_ = ln["words"][min(k, len(ln["words"]) - 1)]["s"]
            st.tw(f"#w{i}_{jj}", {"color": HL.get(tk[0], "#ff6a00"), "scale": 1.12, "duration": 0.08}, ws_)
            st.tw(f"#w{i}_{jj}", {"scale": 1, "duration": 0.2}, ws_ + 0.1)
            k += len(tk)
    for p in pops:
        sb.ui_html(p)

    # ---------------- audio: song + sound effects (+ short trim)
    os.makedirs(out, exist_ok=True)
    mixed = os.path.join(F, "song_sfx_short.wav" if short else "song_sfx.wav")
    src = song
    if short:
        trimmed = os.path.join(F, "short_trim.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", song, "-t", f"{D:.2f}", "-af", f"afade=t=out:st={D - 1.6:.2f}:d=1.6", trimmed], check=True)
        src = trimmed
    sfx.mix(src, [e for e in sfx_ev if e[1] < D - 0.3], mixed)

    if layout == "h":
        css = """
#title{left:0;top:230px;width:1920px;text-align:center;z-index:80;font-family:Rounded,sans-serif;font-size:190px;font-weight:700;color:#fff;
 -webkit-text-stroke:13px #ff6a00;paint-order:stroke fill;text-shadow:0 14px 0 rgba(0,0,0,.15)}
.cap{left:0;width:1920px;bottom:34px;text-align:center;z-index:90}
.pill{display:inline-block;background:rgba(255,255,255,.93);border-radius:60px;padding:14px 46px;box-shadow:0 8px 0 rgba(0,0,0,.12);
 font-family:Rounded,sans-serif;font-size:66px;font-weight:700;color:#3a2a6a}
#bye{left:0;top:330px;width:1920px;text-align:center;z-index:95;font-family:Rounded,sans-serif;font-size:150px;font-weight:700;color:#fff;
 -webkit-text-stroke:12px #ff5a8a;paint-order:stroke fill}
"""
    else:
        css = """
#title{left:0;top:640px;width:1080px;text-align:center;z-index:80;font-family:Rounded,sans-serif;font-size:170px;font-weight:700;color:#fff;
 -webkit-text-stroke:12px #ff6a00;paint-order:stroke fill;text-shadow:0 12px 0 rgba(0,0,0,.15)}
.cap{left:40px;width:1000px;top:250px;text-align:center;z-index:90}
.pill{display:inline-block;background:rgba(255,255,255,.94);border-radius:50px;padding:16px 38px;box-shadow:0 8px 0 rgba(0,0,0,.12);
 font-family:Rounded,sans-serif;font-size:74px;font-weight:700;color:#3a2a6a;line-height:1.15}
#bye{left:0;top:330px;width:1080px;text-align:center;z-index:95;font-family:Rounded,sans-serif;font-size:140px;font-weight:700;color:#fff;
 -webkit-text-stroke:12px #ff5a8a;paint-order:stroke fill;line-height:1.05}
"""
    css += """
#title span{display:inline-block}
.pop{z-index:85;font-family:Rounded,sans-serif;font-size:96px;font-weight:700;-webkit-text-stroke:9px #fff;paint-order:stroke fill;
 text-shadow:0 8px 0 rgba(0,0,0,.18);opacity:0;transform:translate(-50%,-50%);white-space:nowrap}
.w{display:inline-block}
.prop svg{width:100%;height:100%;overflow:visible}
.dot{border-radius:50%;z-index:46;opacity:0}
.drip{width:18px;height:24px;border-radius:50% 50% 50% 50%/60% 60% 40% 40%;background:#8ed0ff;z-index:47;opacity:0}
.confetti{top:-60px;width:22px;height:30px;border-radius:5px;z-index:92}
"""
    n = sb.write(out, "Beach Day!", mixed, css, FONT)
    print(f"built {D:.1f} s ({'short' if short else 'main'}), {len(sb.shots)} shots, beat {beat:.3f}, tweens {n}, sfx {len(sfx_ev)}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "short":
        main("v", short=True)
    else:
        main("h")
