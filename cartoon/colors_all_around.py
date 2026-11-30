"""'Colors All Around!' (2D family colours song). Builds the Hyperframes project from the song's word timings.

    python cartoon/colors_all_around.py           # main video -> cartoon3d/colors
    python cartoon/colors_all_around.py short     # vertical Short (intro + red verse + first chorus) -> cartoon3d/colors_short
Video script (every colour lands on its sung word):
  intro    rainbow title, family in the garden; Mo waves "Hello, friends!", everyone looks around on "what do we see?"
  verse 1  RED     Mo steps up; a big shiny red apple pops in above him, he points at it on every "red"
  chorus   whole family dances; everyone points up on "point", arms wide on "everywhere"
  verse 2  YELLOW  Grandpa steps up and points at the smiling sun, which glows and pulses on every "yellow"
  verse 3  GREEN   Biscuit steps up and rolls over on every "green"; green leaves pop around him
  verse 4  BLUE    Zara steps up; a blue balloon floats up and the sky glows blue on every "blue"
  verse 5  PURPLE  Mom and Dad step up; a purple flower bunch pops in, Mom holds it out on every "purple"
  outro    each colour's prop pops back on its word, everyone waves "Bye-bye", big hop on "love you", bye card
Captions: karaoke; each colour word lights up in its own colour.
"""
import json, math, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import make_video as mv  # noqa: E402
from rig2d import Stage  # noqa: E402
import scene2d  # noqa: E402

F = os.environ.get("CAA_F", os.path.join(ROOT, "videos", "2026-11-30 - Colors All Around"))
OUT = os.environ.get("CAA_OUT", os.path.join(ROOT, "cartoon3d", "colors"))
FONT = os.path.join(ROOT, "assets", "fonts", "Fredoka.ttf")   # SIL Open Font License
rnd = random.Random(12)
COL = {"red": "#ff3b3b", "yellow": "#ffbf00", "green": "#2fb84a", "blue": "#1f8fff", "purple": "#a259ff"}

LAYOUTS = {
    "h": dict(W=1920, H=1080, unit=360, ground=945, cx=960, zoom=1.12, cam_y=40, cam=(960, 700), crop=None,
              slots={"mo": 310, "zara": 510, "mom": 710, "dad": 1215, "grandpa": 1430, "biscuit": 1630},
              rowy={}, pop_dx=(520, 60), pop_y=(200, 170), spot=(960, 290), spot_r=150, sun=(1730, 150, 86)),
    "v": dict(W=1080, H=1920, unit=470, ground=1810, cx=540, zoom=1.0, cam_y=0, cam=(540, 1350), crop="1170 0 607.5 1080",
              slots={"mo": 160, "biscuit": 360, "zara": 930, "mom": 210, "dad": 540, "grandpa": 870},
              rowy={"mom": -190, "dad": -190, "grandpa": -190}, pop_dx=(300, 40), pop_y=(330, 0), spot=(540, 290), spot_r=125,
              sun=(995, 267, 153)),
}


# ---------------------------------------------------------------------------------------------- colour props
def prop_svg(kind):
    if kind == "red":   # shiny apple
        return ('<svg viewBox="-100 -110 200 210"><path d="M0 -60 Q-6 -92 -2 -104" stroke="#7a4a22" stroke-width="10" fill="none" stroke-linecap="round"/>'
                '<path d="M4 -86 Q40 -112 62 -84 Q34 -64 4 -86z" fill="#3fb34a"/>'
                '<path d="M0 -58 Q-40 -86 -76 -56 Q-104 -20 -86 34 Q-66 92 -22 96 Q-6 92 0 84 Q6 92 22 96 Q66 92 86 34 Q104 -20 76 -56 Q40 -86 0 -58z" fill="#ff3b3b"/>'
                '<path d="M0 -58 Q40 -86 76 -56 Q104 -20 86 34 Q66 92 22 96 Q6 92 0 84z" fill="#d62424" opacity="0.5"/>'
                '<ellipse cx="-42" cy="-24" rx="16" ry="26" fill="#fff" opacity="0.55" transform="rotate(20 -42 -24)"/></svg>')
    if kind == "green":  # big leaf
        return ('<svg viewBox="-100 -100 200 200"><path d="M-70 70 Q-90 -50 60 -80 Q90 40 -70 70z" fill="#2fb84a"/>'
                '<path d="M-70 70 Q-10 0 52 -66" stroke="#1d8a34" stroke-width="7" fill="none" stroke-linecap="round"/>'
                '<path d="M-36 34 l-6 -34 M-8 6 l-4 -34 M18 -22 l-2 -30 M-36 34 l34 -4 M-8 6 l34 -2 M18 -22 l30 0" stroke="#1d8a34" stroke-width="4" stroke-linecap="round"/>'
                '<ellipse cx="10" cy="-30" rx="14" ry="30" fill="#fff" opacity="0.25" transform="rotate(45 10 -30)"/></svg>')
    if kind == "blue":   # balloon
        return ('<svg viewBox="-100 -110 200 300"><path d="M0 92 Q-14 130 6 160 Q22 184 0 190" stroke="#5a6a8a" stroke-width="4" fill="none"/>'
                '<ellipse cx="0" cy="-6" rx="78" ry="94" fill="#1f8fff"/><path d="M-10 86 L10 86 L0 100z" fill="#1f8fff"/>'
                '<ellipse cx="22" cy="-6" rx="52" ry="84" fill="#0a6ad6" opacity="0.35"/>'
                '<ellipse cx="-30" cy="-46" rx="16" ry="30" fill="#fff" opacity="0.6" transform="rotate(25 -30 -46)"/></svg>')
    if kind == "purple":  # bunch of flowers
        fl = ""
        for x, y, s in ((-50, -30, 1.0), (40, -50, 1.1), (0, -80, 0.95), (-10, -20, 0.9), (60, 0, 0.85)):
            fl += (f'<g transform="translate({x} {y}) scale({s})">'
                   + "".join(f'<ellipse cx="{22 * math.cos(a):.1f}" cy="{22 * math.sin(a):.1f}" rx="18" ry="13" fill="#a259ff" '
                             f'transform="rotate({math.degrees(a):.0f} {22 * math.cos(a):.1f} {22 * math.sin(a):.1f})"/>'
                             for a in (0, 1.26, 2.51, 3.77, 5.03))
                   + '<circle r="12" fill="#ffd23a"/><circle cx="-4" cy="-4" r="4" fill="#fff6b0"/></g>')
        return ('<svg viewBox="-110 -120 220 240"><path d="M-50 -30 L-6 96 M40 -50 L4 96 M0 -80 L0 96 M-10 -20 L-2 96 M60 0 L8 96" stroke="#3f9a32" stroke-width="7"/>'
                f'{fl}<path d="M-34 60 L34 60 L22 110 L-22 110z" fill="#ff7ac6"/><path d="M-34 60 L34 60" stroke="#e8559f" stroke-width="6"/></svg>')
    return ""


def main(layout="h", short=False):
    L = LAYOUTS[layout]
    CX = L["cx"]
    lines = mv.lyric_lines(open(os.path.join(F, "lyrics.txt"), encoding="utf-8").read())
    words = json.load(open(os.path.join(F, "words.json"), encoding="utf-8"))
    song = os.path.join(F, "song.wav")
    D = mv.probe_duration(song)
    T = mv.time_lines(lines, words, D)
    assert len(T) == 38, len(T)
    out = OUT
    if short:   # intro + red verse + first chorus, song trimmed with a soft fade
        D = round(T[9]["end"] + 3.2, 2)
        song = os.path.join(F, "short.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(F, "song.wav"), "-t", f"{D:.2f}",
                        "-af", f"afade=t=out:st={D - 1.6:.2f}:d=1.6", song], check=True)
        out = OUT + "_short"
    bj = os.path.join(OUT, "beats", "assets", "song.wav.json")
    beat, b0 = 60 / 108, 0.0
    if os.path.exists(bj):
        bt = [b["time"] for b in json.load(open(bj))["beats"]]
        b0 = bt[0] if bt else 0.0
        gaps = sorted(b - a for a, b in zip(bt, bt[1:]))
        if gaps:
            beat = gaps[len(gaps) // 2]
    first, last = T[0]["start"], T[-1]["end"]
    end_card = (D - 2.6) if short else min(D - 3.0, last + 0.8)

    st = Stage(D, unit_px=L["unit"], ground_y=L["ground"], width=L["W"], height=L["H"], cam_origin=L["cam"])
    scene2d.add_to(st, crop=L["crop"])
    # sky glow for the blue verse (inside the camera, behind everyone)
    st.scenery('<div class="abs" id="skyglow" style="inset:0;z-index:1;opacity:0;'
               'background:linear-gradient(rgba(60,165,255,.9) 0%,rgba(60,165,255,.4) 35%,rgba(60,165,255,0) 62%)"></div>')
    slots, rowy = L["slots"], L["rowy"]
    for n, x in slots.items():
        st.add(n, x, z=(8 if n in rowy else 10) + (5 if n in ("mo", "zara", "biscuit") else 0), y=rowy.get(n, 0))
    people = list(slots)
    humans = [n for n in people if n != "biscuit"]

    def sec(a, b):
        return T[a:b + 1]

    def wtimes(a, b, *toks):
        res = []
        for ln in sec(a, b):
            for w in ln["words"]:
                tk = mv.tokens(w["w"])
                if tk and tk[0] in toks:
                    res.append((tk[0], w["s"]))
        return res

    def words_of(a, b):
        return [w for ln in sec(a, b) for w in ln["words"]]

    ready = 0.0
    KIDS = ("mo", "zara")

    def runs(times, gap=0.9):
        out = []
        for t in times:
            if out and t - out[-1][-1] < gap:
                out[-1].append(t)
            else:
                out.append([t])
        return out

    def point_runs(n, times, r_ang=-116, l_ang=-64, side0="r"):
        """one clear held point per run of colour words, alternating arms"""
        if n in KIDS:   # short toddler arms: point out and up, beside the big head, and look up at it
            r_ang, l_ang = -152, -28
        for k, rr in enumerate(runs(times)):
            if n in KIDS:
                side = side0 if k % 2 == 0 else ("l" if side0 == "r" else "r")
                st.rubber_point(n, side, rr[0] - 0.25, -125 if side == "r" else -55, rr[-1] - rr[0] + 0.35)
                st.rot(n, "head", -5 if side == "r" else 5, rr[0] - 0.3, 0.3)
                st.rot(n, "head", 0, rr[-1] + 0.5, 0.3)
                continue
            if n == "grandpa":
                st.rot(n, "head", -5 if (k % 2 == 0) == (side0 == "r") else 5, rr[0] - 0.3, 0.3)
                st.rot(n, "head", 0, rr[-1] + 0.5, 0.3)
            side = side0 if k % 2 == 0 else ("l" if side0 == "r" else "r")
            st.point(n, side, rr[0] - 0.3, r_ang if side == "r" else l_ang, rr[-1] - rr[0] + 0.45)

    def feature(names_x, t0, t1, cam=None):
        cam = L["zoom"] if cam is None else cam
        t0 = max(t0, ready + 1.3)
        for n, x in names_x:
            st.set(f"#c-{n}", {"zIndex": 40}, t0 - 1.3)
            st.tw(f"#c-{n}", {"x": x - slots[n], "scale": 1.18, "transformOrigin": "50% 100%", "duration": 0.8, "ease": "power2.inOut"}, t0 - 1.3)
            if n in rowy:
                st.tw(f"#c-{n}", {"marginTop": -rowy[n], "duration": 0.8, "ease": "power2.inOut"}, t0 - 1.3)
                st.tw(f"#c-{n}", {"marginTop": 0, "duration": 0.8, "ease": "power2.inOut"}, t1 + 0.1)
            st.walk_legs(n, t0 - 1.3, t0 - 0.5, 0.22)
            st.tw(f"#c-{n}", {"x": 0, "scale": 1, "duration": 0.8, "ease": "power2.inOut"}, t1 + 0.1)
            st.walk_legs(n, t1 + 0.1, t1 + 0.9, 0.22)
            st.set(f"#c-{n}", {"zIndex": 15}, t1 + 0.9)
        st.camera(t0 - 1.3, cam, L["cam_y"], 0, 1.0)
        st.camera(t1 + 0.1, 1.0, 0, 0, 0.9)
        stars = [n for n, _ in names_x]
        for n in people:
            if n not in stars:
                st.look(n, t0 - 0.6, 7 if slots[n] < CX else -7, 0.3)
                st.look(n, t1 + 0.2, 0, 0.3)

    # ---------------- pop words + colour bursts (screen space, above the camera)
    pops = []

    def popword(text, t, col):
        i = len(pops)
        side = -1 if i % 2 == 0 else 1
        x = CX + side * (L["pop_dx"][0] + (i % 3) * L["pop_dx"][1]) if len(text) <= 8 else CX
        y = L["pop_y"][0] + ((i // 2) % 2) * L["pop_y"][1]
        pops.append(f'<div class="abs pop" id="pw{i}" style="left:{x:.0f}px;top:{y:.0f}px;color:{col}">{text}</div>')
        st.set(f"#pw{i}", {"opacity": 1, "scale": 0, "rotation": side * rnd.uniform(6, 14)}, t - 0.02)
        st.tw(f"#pw{i}", {"scale": 1, "duration": 0.22, "ease": "back.out(3)"}, t)
        st.tw(f"#pw{i}", {"scale": 0.2, "opacity": 0, "duration": 0.2, "ease": "power2.in"}, t + 0.5)

    bursts = []

    def burst(x, y, col, t, r=200):
        i = len(bursts)
        dots = "".join(f'<div class="abs dot" id="bd{i}_{k}" style="left:{x - 14:.0f}px;top:{y - 14:.0f}px;background:{col}"></div>' for k in range(10))
        bursts.append(dots)
        for k in range(10):
            a = k / 10 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
            rr = r * rnd.uniform(0.7, 1.1)
            st.set(f"#bd{i}_{k}", {"x": 0, "y": 0, "scale": 1, "opacity": 1}, t - 0.01)
            st.tw(f"#bd{i}_{k}", {"x": math.cos(a) * rr, "y": math.sin(a) * rr, "scale": 0.3, "opacity": 0, "duration": 0.55, "ease": "power2.out"}, t)

    # ---------------- props
    sx, sy = L["spot"]
    R = L["spot_r"]
    props = []

    def make_prop(kind):
        props.append(f'<div class="abs prop" id="pr-{kind}" style="left:{sx - R:.0f}px;top:{sy - R:.0f}px;width:{2 * R}px;height:{2 * R}px">'
                     f'{prop_svg(kind)}</div>')
        st.set(f"#pr-{kind}", {"scale": 0, "opacity": 1}, 0)

    def show_prop(kind, t0, t1, hits, dy=0, sc=1.0):
        st.set(f"#pr-{kind}", {"marginTop": dy}, t0 - 0.01)
        st.tw(f"#pr-{kind}", {"scale": sc, "rotation": 0, "duration": 0.45, "ease": "back.out(2.2)"}, t0)
        k = 0
        t = t0 + 0.5
        while t < t1 - 0.6:   # gentle float
            st.tw(f"#pr-{kind}", {"y": -14 if k % 2 == 0 else 0, "duration": beat, "ease": "sine.inOut"}, t)
            t += beat
            k += 1
        for h in hits:   # squash + colour burst on every sung colour word
            st.tw(f"#pr-{kind}", {"scaleX": 1.18 * sc, "scaleY": 0.88 * sc, "duration": 0.08}, h - 0.02)
            st.tw(f"#pr-{kind}", {"scaleX": sc, "scaleY": sc, "duration": 0.3, "ease": "elastic.out(1, 0.4)"}, h + 0.06)
            burst(sx, sy + dy, COL[kind], h, R * 1.5 * sc)
        st.tw(f"#pr-{kind}", {"scale": 0, "rotation": 25, "duration": 0.3, "ease": "back.in(2)"}, t1)
        st.set(f"#pr-{kind}", {"marginTop": 0, "rotation": 0}, t1 + 0.32)

    for kind in ("red", "green", "blue", "purple"):
        make_prop(kind)

    # ---------------- title (rainbow letters)
    rainbow = ["#ff3b3b", "#ff8a00", "#ffbf00", "#2fb84a", "#1f8fff", "#a259ff"]
    letters = ""
    j = 0
    for c in "Colors All Around!":
        if c == " ":
            letters += "<span>&nbsp;</span>"
        else:
            letters += f'<span style="-webkit-text-stroke-color:{rainbow[j % 6]}">{c}</span>'
            j += 1
    st.overlay(f'<div class="abs" id="title"><div>{letters}</div></div>', ui=True)
    st.set("#title span", {"y": -420, "opacity": 0}, 0)
    st.tw("#title span", {"y": 0, "opacity": 1, "duration": 0.75, "ease": "bounce.out", "stagger": 0.04}, 0.25)
    st.tw("#title", {"scale": 0.2, "opacity": 0, "duration": 0.45, "ease": "back.in(1.6)"}, max(3.0, first - 1.0) if first >= 6 else 3.4)
    st.set("#fade", {"opacity": 1}, 0)
    st.tw("#fade", {"opacity": 0, "duration": 0.5}, 0.05)
    for n in people:
        st.blinks(n, 0, D - 1)
        st.bob(n, b0 + beat * max(0, round((1.0 - b0) / beat)), end_card, beat, 4)
    scene2d.animate(st, D, beat)

    # ---------------- intro: Mo waves, everyone looks around on "what do we see?"
    st.wave("mo", T[0]["start"], max(1.6, T[0]["end"] - T[0]["start"] + 0.3))
    for n in people:
        st.sing(n, words_of(0, 1))
        st.look(n, T[1]["start"] + 0.6, -8, 0.25)
        st.look(n, T[1]["start"] + 1.2, 8, 0.3)
        st.look(n, T[1]["end"] + 0.2, 0, 0.3)
    for n in humans:
        st.point(n, "l", T[1]["start"] + 0.4, -28 if n in KIDS else -72, max(0.6, T[1]["end"] - T[1]["start"] - 0.4))

    # ---------------- verse 1 RED: Mo + apple
    v0, v1 = T[2]["start"], T[5]["end"]
    feature([("mo", CX)], v0, v1)
    st.sing("mo", words_of(2, 5))
    reds = [t for _, t in wtimes(2, 5, "red")]
    show_prop("red", v0 - 0.3, v1 + 0.1, reds)
    point_runs("mo", reds)
    for t in reds:
        popword("RED!", t, COL["red"])
    for _, t in wtimes(5, 5, "yummy"):
        st.tw("#c-mo .mo-head", {"rotation": 0, "duration": 0.01}, t)
        st.nod("mo", t, 8, 0.6)

    def chorus(a):
        t0, t1 = T[a]["start"] - 0.2, T[a + 3]["end"] + 0.2
        pt = [t for _, t in wtimes(a + 2, a + 2, "point")]
        ev = [t for _, t in wtimes(a + 3, a + 3, "everywhere")]
        for n in people:
            st.sing(n, words_of(a, a + 3))
            seg_end = (pt[0] - 0.3) if pt else t1
            st.dance(n, t0, seg_end, beat)
            if pt and n in humans:
                st.point(n, "r", pt[0] - 0.15, -152 if n in KIDS else -112, 0.9)
                st.point(n, "l", pt[0] - 0.15, -28 if n in KIDS else -68, 0.9)
                st.dance(n, pt[0] + 1.3, (ev[0] - 0.3) if ev else t1, beat)
            if ev and n in humans:
                st.point(n, "r", ev[0] - 0.15, 200, 0.8)
                st.point(n, "l", ev[0] - 0.15, -20, 0.8)
            if ev:
                st.hop(n, ev[0], 70, 0.5)
        for tok, t in wtimes(a + 1, a + 1, "sky", "ground"):
            for n in humans:
                st.point(n, "r" if tok == "sky" else "l", t - 0.15, -100 if tok == "sky" else 60, 0.5)
            popword("SKY!" if tok == "sky" else "GROUND!", t, "#1f8fff" if tok == "sky" else "#2fb84a")
        for t in ev:
            popword("EVERYWHERE!", t, "#ff6a00")
            for kc, c in enumerate(COL.values()):
                burst(CX + (kc - 2) * (L["W"] * 0.16), L["pop_y"][0] + 40, c, t + kc * 0.06, 130)
        st.camera(t0, 1.05 if layout == "h" else 1.0, 10 if layout == "h" else 0, 0, (t1 - t0) / 2, "sine.inOut")
        st.camera(t0 + (t1 - t0) / 2, 1.0, 0, 0, (t1 - t0) / 2, "sine.inOut")

    chorus(6)

    # sun glow ring (screen space, over the real sun)
    gx, gy, gr = L["sun"]
    st.overlay(f'<div class="abs" id="sunglow" style="left:{gx - gr * 1.5:.0f}px;top:{gy - gr * 1.5:.0f}px;width:{gr * 3:.0f}px;height:{gr * 3:.0f}px;'
               f'border-radius:50%;background:radial-gradient(circle,rgba(255,230,90,.85) 30%,rgba(255,200,0,0) 70%);opacity:0;z-index:2"></div>', ui=True)

    if not short:
        # ---------------- verse 2 YELLOW: Grandpa + the sun
        v0, v1 = T[10]["start"], T[13]["end"]
        feature([("grandpa", CX)], v0, v1)
        st.sing("grandpa", words_of(10, 13))
        yel = [t for _, t in wtimes(10, 13, "yellow", "sunny", "sun")]
        point_runs("grandpa", yel, -116, -66, "l")
        for k, t in enumerate(yel):
            st.tw("#sunglow", {"opacity": 1, "scale": 1.25, "duration": 0.12}, t)
            st.tw("#sunglow", {"opacity": 0, "scale": 1, "duration": 0.6, "ease": "power2.out"}, t + 0.2)
            burst(gx, gy, COL["yellow"], t, gr * 1.6)
            popword("YELLOW!", t, COL["yellow"])
        for _, t in wtimes(13, 13, "hello"):
            st.wave("grandpa", t - 0.2, 1.4, "r")
        PFX = {"mo": "mo", "zara": "zr", "mom": "mm", "dad": "dd", "grandpa": "gp", "biscuit": "bs"}
        for n in people:   # everyone looks up at the sun
            if n != "grandpa":
                st.look(n, v0 + 0.2, 8, 0.4)
                st.tw(f"#c-{n} .{PFX[n]}-pupils", {"y": -6, "duration": 0.3}, v0 + 0.2)
                st.tw(f"#c-{n} .{PFX[n]}-pupils", {"y": 0, "duration": 0.3}, v1)

        # ---------------- verse 3 GREEN: Biscuit rolls in the grass
        v0, v1 = T[14]["start"], T[17]["end"]
        feature([("biscuit", CX)], v0, v1)
        st.sing("biscuit", words_of(14, 17))
        st.wag("biscuit", v0, v1, 0.14)
        greens = [t for _, t in wtimes(14, 17, "green")]
        show_prop("green", v0 - 0.3, v1 + 0.1, greens)
        for t in greens:
            popword("GREEN!", t, COL["green"])
        for _, t in wtimes(17, 17, "rolls"):
            st.tw("#c-biscuit svg", {"rotation": 360, "transformOrigin": "50% 70%", "duration": 0.7, "ease": "power2.inOut"}, t)
            st.set("#c-biscuit svg", {"rotation": 0}, t + 0.72)
            st.tw("#c-biscuit", {"y": -40, "duration": 0.35, "ease": "power2.out"}, t)
            st.tw("#c-biscuit", {"y": 0, "duration": 0.35, "ease": "power2.in"}, t + 0.35)

    chorus(18) if not short else None

    if not short:
        # ---------------- verse 4 BLUE: Zara, balloon, sky glows
        v0, v1 = T[22]["start"], T[25]["end"]
        feature([("zara", CX)], v0, v1)
        st.sing("zara", words_of(22, 25))
        blues = [t for _, t in wtimes(22, 25, "blue", "sky")]
        show_prop("blue", v0 - 0.3, v1 + 0.1, blues)
        point_runs("zara", blues)
        for k, t in enumerate(blues):
            st.tw("#skyglow", {"opacity": 0.32, "duration": 0.12}, t)
            st.tw("#skyglow", {"opacity": 0, "duration": 0.7}, t + 0.25)
            popword("BLUE!", t, COL["blue"])
        for _, t in wtimes(25, 25, "loves"):
            st.hop("zara", t, 110, 0.55)
            st.clap("zara", t - 0.35, [t + 0.3, t + 0.7])

        # ---------------- verse 5 PURPLE: Mom (and Dad) with flowers
        v0, v1 = T[26]["start"], T[29]["end"]
        feature([("mom", CX - 120), ("dad", CX + 120)], v0, v1)
        st.sing("mom", words_of(26, 29))
        st.sing("dad", words_of(26, 29))
        purps = [t for _, t in wtimes(26, 29, "purple")]
        show_prop("purple", v0 - 0.3, v1 + 0.1, purps, dy=-0.13 * L["H"] if layout == "h" else -0.08 * L["H"], sc=0.72)
        point_runs("mom", purps, -110, -72, "l")
        point_runs("dad", purps, -108, -70, "r")
        for t in purps:
            popword("PURPLE!", t, COL["purple"])
        for _, t in wtimes(29, 29, "pretty"):
            st.spin("mom", t, 0.7)

    if not short:
        chorus(30)
        # ---------------- outro: each colour pops back on its word
        mini = {"red": "red", "yellow": None, "green": "green", "blue": "blue", "purple": "purple"}
        for tok, t in wtimes(34, 35, "red", "yellow", "green", "blue", "purple"):
            if mini[tok]:
                st.tw(f"#pr-{tok}", {"scale": 0.75, "x": (list(COL).index(tok) - 2) * L["W"] * 0.17, "y": -40, "rotation": 0,
                                    "duration": 0.3, "ease": "back.out(2)"}, t - 0.05)
                burst(sx + (list(COL).index(tok) - 2) * L["W"] * 0.17, sy - 40, COL[tok], t, 150)
            else:
                st.tw("#sunglow", {"opacity": 1, "scale": 1.25, "duration": 0.12}, t)
                st.tw("#sunglow", {"opacity": 0, "scale": 1, "duration": 0.6}, t + 0.2)
        for kind in ("red", "green", "blue", "purple"):
            st.tw(f"#pr-{kind}", {"scale": 0, "duration": 0.3, "ease": "back.in(2)"}, T[36]["start"] - 0.2)
        for n in people:
            st.sing(n, words_of(34, 37))
            st.dance(n, T[34]["start"] - 0.2, T[35]["end"] + 0.1, beat)
        for n in humans:
            st.wave(n, T[37]["start"] - 0.3, T[37]["end"] - T[37]["start"] + 1.0, "r" if n != "grandpa" else "l")
        st.wag("biscuit", T[37]["start"], T[37]["end"] + 1.5)
        for _, t in wtimes(37, 37, "love"):
            for n in people:
                st.hop(n, t, 120, 0.6)

    # ---------------- end card + confetti
    if short:
        st.overlay('<div class="abs" id="bye">Watch the<br>full song!</div>', ui=True)
        st.tw(".cap", {"opacity": 0, "duration": 0.2}, end_card - 0.2)
    else:
        st.overlay('<div class="abs" id="bye">Bye bye, friends!</div>', ui=True)
    st.set("#bye", {"scale": 0, "opacity": 1}, 0)
    st.tw("#bye", {"scale": 1, "duration": 0.6, "ease": "back.out(2)"}, end_card)
    for i in range(44):
        c = list(COL.values())[i % 5]
        st.overlay(f'<div class="abs confetti" id="cf{i}" style="background:{c};left:{rnd.randint(40, L["W"] - 40)}px"></div>', ui=True)
        st.tw(f"#cf{i}", {"y": L["H"] + 170, "rotation": rnd.randint(200, 720), "x": rnd.randint(-120, 120),
                          "duration": rnd.uniform(2.4, 3.6), "ease": "none"}, end_card - 0.1 + rnd.uniform(0, 1.2))
    st.tw("#fade", {"opacity": 1, "duration": 0.6 if short else 0.8}, D - (0.6 if short else 0.9))

    # ---------------- karaoke captions (colour words in their own colour)
    for i, ln in enumerate(T):
        if short and ln["start"] > end_card - 0.4:
            break
        ws = "".join(f'<span class="w" id="w{i}_{k}">{w}</span> ' for k, w in enumerate(ln["line"].split()))
        st.overlay(f'<div class="abs cap" id="cap{i}"><div class="pill">{ws}</div></div>', ui=True)
        s = ln["start"] - 0.25
        nxt = T[i + 1]["start"] - 0.25 if i + 1 < len(T) else ln["end"] + 1.5
        e = min(nxt, ln["end"] + 1.2)
        st.set(f"#cap{i}", {"opacity": 0}, 0)
        st.tw(f"#cap{i}", {"opacity": 1, "duration": 0.2, "ease": "power2.out"}, s)
        st.tw(f"#cap{i}", {"opacity": 0, "duration": 0.15}, e - 0.15)
        k = 0
        for j, w in enumerate(ln["line"].split()):
            tk = mv.tokens(w)
            if not tk:
                continue
            ws_ = ln["words"][min(k, len(ln["words"]) - 1)]["s"]
            col = COL.get(tk[0], "#ff6a00")
            st.tw(f"#w{i}_{j}", {"color": col, "scale": 1.14 if tk[0] in COL else 1.1, "duration": 0.08}, ws_)
            st.tw(f"#w{i}_{j}", {"scale": 1, "duration": 0.2}, ws_ + 0.1)
            k += len(tk)
    for x in props + bursts + pops:
        st.overlay(x, ui=True)

    W = L["W"]
    if layout == "h":
        css = f"""
#title{{left:0;top:230px;width:{W}px;text-align:center;z-index:50;font-family:Rounded,sans-serif;font-size:160px;font-weight:700;color:#fff;
 -webkit-text-stroke:12px #ff6a00;paint-order:stroke fill;text-shadow:0 14px 0 rgba(0,0,0,.15)}}
.cap{{left:0;width:{W}px;bottom:34px;text-align:center;z-index:60}}
.pill{{display:inline-block;background:rgba(255,255,255,.93);border-radius:60px;padding:14px 46px;box-shadow:0 8px 0 rgba(0,0,0,.12);
 font-family:Rounded,sans-serif;font-size:66px;font-weight:700;color:#3a2a6a}}
#bye{{left:0;top:330px;width:{W}px;text-align:center;z-index:70;font-family:Rounded,sans-serif;font-size:150px;font-weight:700;color:#fff;
 -webkit-text-stroke:12px #ff5a8a;paint-order:stroke fill}}
"""
    else:
        css = f"""
#title{{left:0;top:150px;width:{W}px;text-align:center;z-index:50;font-family:Rounded,sans-serif;font-size:132px;font-weight:700;color:#fff;
 -webkit-text-stroke:11px #ff6a00;paint-order:stroke fill;text-shadow:0 12px 0 rgba(0,0,0,.15);line-height:1}}
.cap{{left:40px;width:1000px;top:450px;text-align:center;z-index:60}}
.pill{{display:inline-block;background:rgba(255,255,255,.94);border-radius:50px;padding:16px 38px;box-shadow:0 8px 0 rgba(0,0,0,.12);
 font-family:Rounded,sans-serif;font-size:74px;font-weight:700;color:#3a2a6a;line-height:1.15}}
#bye{{left:0;top:330px;width:{W}px;text-align:center;z-index:70;font-family:Rounded,sans-serif;font-size:140px;font-weight:700;color:#fff;
 -webkit-text-stroke:12px #ff5a8a;paint-order:stroke fill;line-height:1.05}}
"""
    css += """
#title span{display:inline-block}
.pop{z-index:55;font-family:Rounded,sans-serif;font-size:96px;font-weight:700;-webkit-text-stroke:9px #fff;paint-order:stroke fill;
 text-shadow:0 8px 0 rgba(0,0,0,.18);opacity:0;transform:translate(-50%,-50%);white-space:nowrap}
.w{display:inline-block}
.prop{z-index:45}.prop svg{width:100%;height:100%;overflow:visible}
.dot{width:28px;height:28px;border-radius:50%;z-index:46;opacity:0}
.confetti{top:-60px;width:22px;height:30px;border-radius:5px;z-index:65}
"""
    n = st.write(out, "Colors All Around!", audio=song, extra_css=css, fonts_from=FONT)
    print(f"built {D:.1f} s ({'short' if short else 'main'}), beat {beat:.3f}, first line {first:.1f} s, tweens {n}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "short":
        main("v", short=True)
    else:
        main("h")
