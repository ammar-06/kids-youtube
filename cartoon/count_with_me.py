"""'Count With Me!' (counting 1 to 5) in the park.

    python cartoon/count_with_me.py [short]
Script:
  intro    everyone waves, counts 1-5 on their fingers... (hops) on "one to five"
  verse 1  Dad steps up and points at the ONE big sun, which glows; a "1" badge pops on the sun
  chorus   numbers 1-2-3-4-5 pop across the sky, one hop per number, big hop on "whee", hands up "hold your fingers"
  verse 2  Zara steps up: TWO butterflies flutter in and get counted 1, 2
  verse 3  Grandpa steps up: THREE birds land in a row and get counted; they hop on "tweet"
  verse 4  Mo steps up: FOUR red apples pop in one by one, counted 1 to 4
  verse 5  Mom and Biscuit step up: FIVE flowers grow, counted 1 to 5
  outro    numbers again, high five, claps, bye-bye with 1-2-3
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import family_song as fs  # noqa: E402
import colors_all_around as caa  # noqa: E402

ROOT = os.path.dirname(HERE)
NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "1": 1, "2": 2, "3": 3, "4": 4, "5": 5}
NCOL = {1: "#ff3b3b", 2: "#ff8a00", 3: "#2fb84a", 4: "#1f8fff", 5: "#a259ff"}
HL = {k: NCOL[v] for k, v in NUM.items()}


def butterfly(c1, c2):
    return (f'<svg viewBox="-60 -50 120 100"><path d="M0 0 Q-52 -52 -48 -8 Q-48 20 0 8z" fill="{c1}"/><path d="M0 0 Q52 -52 48 -8 Q48 20 0 8z" fill="{c1}"/>'
            f'<path d="M0 4 Q-36 36 -16 40 Q0 36 0 12z" fill="{c2}"/><path d="M0 4 Q36 36 16 40 Q0 36 0 12z" fill="{c2}"/>'
            f'<circle cx="-24" cy="-16" r="7" fill="#fff" opacity="0.7"/><circle cx="24" cy="-16" r="7" fill="#fff" opacity="0.7"/>'
            f'<ellipse cx="0" cy="8" rx="6" ry="22" fill="#4a2e4a"/><path d="M-3 -12 Q-10 -30 -16 -34 M3 -12 Q10 -30 16 -34" stroke="#4a2e4a" stroke-width="3" fill="none"/></svg>')


def bird(col):
    return (f'<svg viewBox="-60 -60 120 120"><ellipse cx="0" cy="10" rx="44" ry="38" fill="{col}"/><circle cx="18" cy="-22" r="28" fill="{col}"/>'
            f'<ellipse cx="-8" cy="18" rx="26" ry="18" fill="#fff" opacity="0.35"/><path d="M-30 0 Q-56 -10 -50 22 Q-34 18 -24 10z" fill="{col}" opacity="0.8"/>'
            f'<circle cx="26" cy="-28" r="6" fill="#1a1a2a"/><circle cx="28" cy="-30" r="2" fill="#fff"/><path d="M42 -22 L58 -16 L42 -10z" fill="#ffb400"/>'
            f'<path d="M-6 46 v10 M8 46 v10" stroke="#ff8a00" stroke-width="5" stroke-linecap="round"/></svg>')


def flower(col):
    pet = "".join(f'<ellipse cx="{30 * math.cos(a):.1f}" cy="{30 * math.sin(a):.1f}" rx="24" ry="17" fill="{col}" '
                  f'transform="rotate({math.degrees(a):.0f} {30 * math.cos(a):.1f} {30 * math.sin(a):.1f})"/>' for a in (0, 1.26, 2.51, 3.77, 5.03))
    return (f'<svg viewBox="-60 -60 120 160"><path d="M0 20 Q-6 60 0 96" stroke="#3f9a32" stroke-width="8" fill="none"/>'
            f'<ellipse cx="16" cy="64" rx="16" ry="8" fill="#4fae3c" transform="rotate(-30 16 64)"/>{pet}<circle r="16" fill="#ffd23a"/></svg>')


def group(c, gid, svgs, size):
    """n items in a gentle arc at the prop spot; returns their screen centres"""
    sx, sy = c.L["spot"]
    if c.layout == "h":
        sy -= 85
    n = len(svgs)
    span = min(c.L["W"] * 0.62, size * 1.25 * n)
    pts = []
    for k, svg in enumerate(svgs):
        x = sx + (k - (n - 1) / 2) * (span / max(1, n - 1) if n > 1 else 0)
        y = sy + 26 * abs(k - (n - 1) / 2) ** 1.3
        pts.append((x, y))
        c.make_prop(f"{gid}{k}", svg, x, y, size / 2)
        c.extra_ui.append(f'<div class="abs badge" id="bg-{gid}{k}" style="left:{x - 34:.0f}px;top:{y + size / 2 - 30:.0f}px">{k + 1}</div>')
        c.st.set(f"#bg-{gid}{k}", {"scale": 0, "opacity": 1}, 0)
    return pts


def count_in(c, gid, pts, t0, t1, col, step=0.32):
    """items pop in one at a time with their number badge, stay (floating) until t1"""
    for k, (x, y) in enumerate(pts):
        t = t0 + k * step
        c.show_prop(f"{gid}{k}", t, t1, (), col)
        c.st.tw(f"#bg-{gid}{k}", {"scale": 1, "duration": 0.3, "ease": "back.out(3)"}, t + 0.1)
        c.st.tw(f"#bg-{gid}{k}", {"scale": 0, "duration": 0.25}, t1)
        c.burst(x, y, col, t + 0.05, 90, 8)


def number_words(c, a, b):
    return [(NUM[tok], t) for tok, t in c.wtimes(a, b, *NUM.keys())]


def bounce_group(c, gid, n, times):
    for t in times:
        for k in range(n):
            c.st.tw(f"#pr-{gid}{k}", {"y": -36, "duration": 0.12, "ease": "power2.out"}, t + k * 0.05)
            c.st.tw(f"#pr-{gid}{k}", {"y": 0, "duration": 0.2, "ease": "bounce.out"}, t + 0.12 + k * 0.05)


def count_verse(c, a, star, gid, svgs, size, col, extra=None):
    st, T = c.st, c.T
    c.feature(star, T[a]["start"], T[a + 3]["end"])
    for n, _ in star:
        st.sing(n, c.words_of(a, a + 3))
    pts = group(c, gid, svgs, size)
    count_in(c, gid, pts, T[a + 1]["start"] - 0.1, T[a + 3]["end"] + 0.2, col,
             step=min(0.34, max(0.18, (T[a + 1]["end"] - T[a + 1]["start"]) / (len(svgs) + 1))))
    for num, t in number_words(c, a, a):
        c.popword(str(num), t, NCOL[num])
    late = [t for _, t in number_words(c, a + 2, a + 3)]
    bounce_group(c, gid, len(svgs), late)
    for t in late:
        c.popword(str(len(svgs)), t, col)
    for n, _ in star:
        if n in c.humans:
            c.point_runs(n, [t for _, t in number_words(c, a, a)] + late, "r")
    if extra:
        extra(c, a, pts)


def v_sun(c, a):
    st, T = c.st, c.T
    c.feature([("dad", c.CX)], T[a]["start"], T[a + 3]["end"])
    st.sing("dad", c.words_of(a, a + 3))
    gx, gy, gr = c.L["sun"]
    c.extra_ui.append(f'<div class="abs" id="sunglow" style="left:{gx - gr * 1.5:.0f}px;top:{gy - gr * 1.5:.0f}px;width:{gr * 3:.0f}px;height:{gr * 3:.0f}px;'
                      f'border-radius:50%;background:radial-gradient(circle,rgba(255,230,90,.85) 30%,rgba(255,200,0,0) 70%);opacity:0;z-index:2"></div>')
    c.extra_ui.append(f'<div class="abs badge big" id="bg-sun" style="left:{gx - gr - 60:.0f}px;top:{gy + gr * 0.6:.0f}px">1</div>')
    st.set("#bg-sun", {"scale": 0, "opacity": 1}, 0)
    hits = [t for _, t in number_words(c, a, a + 3)] + [t for _, t in c.wtimes(a + 1, a + 3, "sun")]
    for t in sorted(hits):
        st.tw("#sunglow", {"opacity": 1, "scale": 1.25, "duration": 0.12}, t)
        st.tw("#sunglow", {"opacity": 0, "scale": 1, "duration": 0.6, "ease": "power2.out"}, t + 0.2)
    st.tw("#bg-sun", {"scale": 1, "duration": 0.35, "ease": "back.out(3)"}, T[a + 1]["start"])
    st.tw("#bg-sun", {"scale": 0, "duration": 0.25}, T[a + 3]["end"] + 0.3)
    for num, t in number_words(c, a, a + 2):
        c.popword("1", t, NCOL[1])
    c.point_runs("dad", [t for _, t in number_words(c, a, a + 3)], "l")
    for _, t in c.wtimes(a + 3, a + 3, "hello"):
        st.wave("dad", t - 0.2, 1.3, "r")


def v_butterflies(c, a):
    def extra(c, a, pts):
        for k in range(2):   # flutter: wings + little loops
            c.st.tw(f"#pr-bf{k} svg", {"scaleX": 0.4, "transformOrigin": "50% 50%", "duration": 0.1, "yoyo": True, "repeat": 120, "ease": "sine.inOut"}, c.T[a + 1]["start"])
            c.st.tw(f"#pr-bf{k}", {"x": 40 if k == 0 else -40, "rotation": 10 if k == 0 else -10, "duration": 0.7, "yoyo": True, "repeat": 9, "ease": "sine.inOut"}, c.T[a + 2]["start"])
    count_verse(c, a, [("zara", c.CX)], "bf", [butterfly("#ff7ac6", "#ffd1ec"), butterfly("#ffbf00", "#fff0a8")], 170, NCOL[2], extra)


def v_birds(c, a):
    def extra(c, a, pts):
        for _, t in c.wtimes(a + 3, a + 3, "tweet"):
            bounce_group(c, "bd", 3, [t])
            c.popword("TWEET!", t, "#1f8fff")
    count_verse(c, a, [("grandpa", c.CX)], "bd", [bird("#4aa8ff"), bird("#ff8a5a"), bird("#7ad04a")], 150, NCOL[3], extra)


def v_apples(c, a):
    count_verse(c, a, [("mo", c.CX)], "ap", [caa.prop_svg("red")] * 4, 140, NCOL[4])


def v_flowers(c, a):
    def extra(c, a, pts):
        for _, t in c.wtimes(a + 1, a + 1, "alive"):
            for k in range(5):
                c.st.tw(f"#pr-fl{k}", {"rotation": 360, "duration": 0.6, "ease": "back.out(1.5)"}, t + k * 0.06)
                c.st.set(f"#pr-fl{k}", {"rotation": 0}, t + 0.7 + k * 0.06)
            c.popword("ALIVE!", t, "#ff3b8a")
    count_verse(c, a, [("mom", c.CX - 110), ("biscuit", c.CX + 140)], "fl",
                [flower(cl) for cl in ("#ff7ac6", "#ffbf00", "#a259ff", "#ff5a5f", "#4aa8ff")], 120, NCOL[5], extra)


def numbers_row(c, items):
    """1..5 pop across the screen at their sung times"""
    W = c.L["W"]
    for num, t in items:
        x = W * (0.16 + 0.17 * (num - 1))
        i = len(c.extra_ui)
        c.extra_ui.append(f'<div class="abs badge big" id="nr{i}" style="left:{x - 60:.0f}px;top:{c.L["pop_y"][0] - 40:.0f}px;background:{NCOL[num]}">{num}</div>')
        c.st.set(f"#nr{i}", {"scale": 0, "opacity": 1}, 0)
        c.st.tw(f"#nr{i}", {"scale": 1, "rotation": 0, "duration": 0.25, "ease": "back.out(3)"}, t)
        c.st.tw(f"#nr{i}", {"scale": 0, "duration": 0.25, "ease": "back.in(2)"}, t + 1.6)


def chorus(c, a):
    st, T = c.st, c.T
    t0, t1 = T[a]["start"] - 0.2, T[a + 3]["end"] + 0.2
    nums = number_words(c, a + 1, a + 1)
    for n in c.people:
        st.sing(n, c.words_of(a, a + 3))
        st.dance(n, t0, T[a]["end"] + 0.1, c.beat)
        for _, t in nums:
            st.hop(n, t - 0.06, 55, 0.36)
    numbers_row(c, nums)
    for _, t in c.wtimes(a + 1, a + 1, "whee"):
        for n in c.people:
            st.hop(n, t, 120, 0.55)
        c.popword("WHEE!", t, "#a259ff", center=True)
    for _, t in c.wtimes(a + 2, a + 2, "fingers"):
        for n in c.humans:
            st.point(n, "r", t - 0.25, -150 if n in fs.KIDS else -110, 1.0)
    s, e = T[a + 3]["start"], T[a + 3]["end"]
    for n in c.people:
        st.dance(n, s - 0.1, e + 0.2, c.beat)
    st.camera(t0, 1.04 if c.layout == "h" else 1.0, 8 if c.layout == "h" else 0, 0, (t1 - t0) / 2, "sine.inOut")
    st.camera(t0 + (t1 - t0) / 2, 1.0, 0, 0, (t1 - t0) / 2, "sine.inOut")


def intro(c):
    st, T = c.st, c.T
    for n in c.humans:
        st.wave(n, T[0]["start"], 1.4, "r" if n != "grandpa" else "l")
    for _, t in c.wtimes(1, 1, "one", "five", "1", "5"):
        for n in c.people:
            st.hop(n, t - 0.08, 70, 0.42)
    numbers_row(c, [(num, t) for num, t in number_words(c, 1, 1)])


def outro(c, a):
    st, T = c.st, c.T
    nums = number_words(c, a, a)
    numbers_row(c, nums)
    for n in c.people:
        for _, t in nums:
            st.hop(n, t - 0.06, 55, 0.36)
    for _, t in c.wtimes(a + 1, a + 1, "high"):
        for n in c.humans:
            st.point(n, "r", t - 0.25, -150 if n in fs.KIDS else -110, 0.8)
        c.popword("HIGH FIVE!", t, "#ff6a00", center=True)
    for _, t in c.wtimes(a + 2, a + 2, "clap"):
        for n in c.people:
            st.clap(n, t - 0.35, [t, t + 0.4])
    numbers_row(c, number_words(c, a + 3, a + 3))


SPEC = dict(
    folder=os.path.join(ROOT, "videos", "2026-11-30 - Count With Me"),
    out=os.path.join(ROOT, "cartoon3d", "countwithme"),
    title="Count With Me!", theme="park", bpm=104, highlight=HL, seed=31,
    slots={"h": {"dad": 330, "zara": 540, "biscuit": 740, "mo": 1200, "mom": 1400, "grandpa": 1600}},
    intro=intro, verses=[v_sun, v_butterflies, v_birds, v_apples, v_flowers], chorus=chorus, outro=outro,
    css=""".badge{z-index:47;width:68px;height:68px;border-radius:50%;background:#ff6a00;color:#fff;font-family:Rounded,sans-serif;font-weight:700;
 font-size:46px;text-align:center;line-height:68px;box-shadow:0 6px 0 rgba(0,0,0,.15);opacity:0;border:5px solid #fff}
.badge.big{width:120px;height:120px;font-size:84px;line-height:110px}""",
)

if __name__ == "__main__":
    fs.cli(SPEC)
