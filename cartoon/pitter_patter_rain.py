"""'Pitter Patter Rain' (weather song) on the rainy street.

    python cartoon/pitter_patter_rain.py [short]
Script:
  intro    sunny street; on "clouds are coming" grey clouds roll in and the sky turns grey; everyone looks up
  verse 1  rain starts. Zara steps up: a big raindrop squashes on every "drip"; on "catch" it drops into her hands
  chorus   everyone holds palms up to the rain, hops with splashes on "splish/splash", the sky flashes blue on "blue"
  verse 2  Dad steps up: his umbrella pops open on every "wide"; everyone huddles "side by side"
  verse 3  Biscuit steps up: a puddle appears, water splashes on every splish / splash / splosh; bubbles on "wash"
  verse 4  Mo steps up and twirls on every "twirl" / "whirl" / "round", sparkles fly
  verse 5  the rain stops, the sky clears and a rainbow appears; Mom and Grandpa point at it on every "look"
  outro    drip-drop-splish-splash moves, everyone twirls, the sun glows on "sun comes out", bye-bye
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import family_song as fs  # noqa: E402

ROOT = os.path.dirname(HERE)
HL = {"drip": "#1f8fff", "drop": "#1f8fff", "splish": "#20b8d8", "splash": "#20b8d8", "splosh": "#20b8d8", "wide": "#ff5a5f",
      "twirl": "#a259ff", "whirl": "#a259ff", "look": "#ff8a00", "rain": "#1f8fff", "rainbow": "#ff3b8a", "grey": "#7f8ea8", "blue": "#1f8fff",
      "sun": "#ffb400"}
WATER = "#4aa8ff"

DROP_SVG = ('<svg viewBox="-60 -80 120 150"><path d="M0 -76 Q40 -14 44 22 Q46 64 0 66 Q-46 64 -44 22 Q-40 -14 0 -76z" fill="#4aa8ff"/>'
            '<path d="M0 -76 Q40 -14 44 22 Q46 64 0 66z" fill="#2a86e0" opacity="0.45"/><ellipse cx="-16" cy="6" rx="10" ry="20" fill="#fff" opacity="0.7"/>'
            '<circle cx="-14" cy="30" r="6" fill="#1a1a2a"/><circle cx="14" cy="30" r="6" fill="#1a1a2a"/><path d="M-10 44 Q0 54 10 44" stroke="#1a1a2a" stroke-width="4" fill="none" stroke-linecap="round"/></svg>')
UMB_SVG = ('<svg viewBox="-200 -130 400 330"><path d="M0 -10 L0 170 Q0 196 -24 192" stroke="#5a3a2a" stroke-width="12" fill="none" stroke-linecap="round"/>'
           '<path d="M-190 0 Q-180 -120 0 -124 Q180 -120 190 0 Q160 -26 128 0 Q96 -26 64 0 Q32 -26 0 0 Q-32 -26 -64 0 Q-96 -26 -128 0 Q-160 -26 -190 0z" fill="#ff5a5f"/>'
           '<path d="M-128 0 Q-96 -26 -64 0 Q-60 -90 0 -124 Q-110 -110 -128 0z M64 0 Q96 -26 128 0 Q110 -110 0 -124 Q60 -90 64 0z" fill="#ffd23a"/>'
           '<circle cx="0" cy="-126" r="9" fill="#5a3a2a"/></svg>')


def rain_layer(c, t_on, t_off, n=95):
    """falling drops (screen space, under captions); container fades in/out"""
    W, H = c.L["W"], c.L["H"]
    html = '<div class="abs" id="rain" style="inset:0;z-index:48;opacity:0;pointer-events:none">'
    for k in range(n):
        x = c.rnd.uniform(0, W)
        html += f'<div class="abs drop" id="rd{k}" style="left:{x:.0f}px;top:-60px"></div>'
    html += "</div>"
    c.extra_ui.append(html)
    for k in range(n):
        dur = c.rnd.uniform(0.7, 1.05)
        c.st.tw(f"#rd{k}", {"y": H + 120, "duration": dur, "repeat": int((t_off - t_on) / dur) + 3, "ease": "none"}, max(0, t_on - 1.2 + c.rnd.uniform(0, dur)))
    c.st.tw("#rain", {"opacity": 1, "duration": 0.8}, t_on)
    c.st.tw("#rain", {"opacity": 0, "duration": 1.0}, t_off)


def feet_y(c):
    return 972 if c.layout == "h" else 1800


def splash(c, x, t, big=1.0):
    c.burst(x, feet_y(c), WATER, t, 120 * big, 10)


def intro(c):
    st, T = c.st, c.T
    for n in c.humans:
        st.wave(n, T[0]["start"], 1.4, "r" if n != "grandpa" else "l")
    st.set("#raincl", {"y": -460}, 0)
    t = T[1]["start"]
    st.tw("#raincl", {"y": 0, "duration": 2.2, "ease": "power2.out"}, t)
    st.tw("#greysky", {"opacity": 1, "duration": 2.0}, t + 0.3)
    for n in c.people:
        st.look(n, t + 0.2, 0, 0.2)
        st.tw(f"#c-{n} .{fs.PFX[n]}-pupils", {"y": -7, "duration": 0.3}, t + 0.2)
        st.tw(f"#c-{n} .{fs.PFX[n]}-pupils", {"y": 0, "duration": 0.3}, T[1]["end"] + 0.6)
    for _, t2 in c.wtimes(1, 1, "one", "two", "three", "1", "2", "3"):
        for n in c.people:
            st.hop(n, t2 - 0.08, 50, 0.4)


def v_drip(c, a):
    st, T = c.st, c.T
    c.feature([("zara", c.CX)], T[a]["start"], T[a + 3]["end"])
    st.sing("zara", c.words_of(a, a + 3))
    c.make_prop("drip", DROP_SVG)
    drips = [t for _, t in c.wtimes(a, a + 2, "drip", "drop")]
    c.show_prop("drip", T[a]["start"] - 0.3, None, drips, WATER, at=c.L["spot"])
    for _, t in c.wtimes(a, a + 2, "drip", "drop"):
        c.popword("DRIP!" if t in drips[::2] else "DROP!", t, HL["drip"])
    s, e = T[a + 3]["start"], T[a + 3]["end"]
    st.hands_to("zara", s - 0.3, 0.3, st.clap_pts("zara", "mid", False))
    st.arms_rest("zara", e + 0.4, 0.3)
    st.tw("#pr-drip", {"y": (0.4 if c.layout == "h" else 0.5) * c.L["H"], "scale": 0.45, "duration": 0.55, "ease": "power2.in"}, s)
    st.tw("#pr-drip", {"scale": 0, "duration": 0.2}, s + 0.6)
    st.set("#pr-drip", {"y": 0}, s + 0.85)
    for _, t in c.wtimes(a + 3, a + 3, "catch"):
        c.popword("CATCH!", t, "#ff8a00", center=True)
        st.hop("zara", t + 0.2, 80, 0.5)


def v_umbrella(c, a):
    st, T = c.st, c.T
    c.feature([("dad", c.CX)], T[a]["start"], T[a + 3]["end"])
    st.sing("dad", c.words_of(a, a + 3))
    if c.layout == "h":
        c.make_prop("umb", UMB_SVG, c.CX + 30, 150, 230)
    else:
        c.make_prop("umb", UMB_SVG, c.CX, 300, 200)
    s0, e0 = T[a]["start"] - 0.4, T[a + 3]["end"] + 0.2
    st.tw("#pr-umb", {"scale": 1, "scaleX": 0.25, "duration": 0.4, "ease": "back.out(2)"}, s0)
    for _, t in c.wtimes(a, a + 3, "wide", "open"):
        st.tw("#pr-umb", {"scaleX": 0.25, "duration": 0.1}, t - 0.25)
        st.tw("#pr-umb", {"scaleX": 1, "duration": 0.35, "ease": "back.out(2.5)"}, t - 0.12)
    for _, t in c.wtimes(a, a + 3, "wide"):
        c.popword("WIDE!", t, HL["wide"])
    st.point("dad", "r", s0, -100, e0 - s0 - 0.3)
    st.tw("#pr-umb", {"scale": 0, "duration": 0.3, "ease": "back.in(2)"}, e0)
    for _, t in c.wtimes(a + 3, a + 3, "side"):
        for n in c.people:
            if n != "dad":
                st.tw(f"#c-{n}", {"x": (c.CX - c.slots[n]) * 0.12, "duration": 0.4, "ease": "power2.out"}, t - 0.2)
                st.tw(f"#c-{n}", {"x": 0, "duration": 0.5, "ease": "power2.inOut"}, e0 + 0.2)
        break
    for _, t in c.wtimes(a + 3, a + 3, "dry"):
        c.popword("DRY!", t, "#ff8a00", center=True)


def v_puddle(c, a):
    st, T = c.st, c.T
    c.feature([("biscuit", c.CX)], T[a]["start"], T[a + 3]["end"])
    st.sing("biscuit", c.words_of(a, a + 3))
    c.extra_ui.append(f'<div class="abs" id="puddle" style="left:{c.CX - 220}px;top:{feet_y(c) - 34}px;width:440px;height:68px;border-radius:50%;'
                      f'background:radial-gradient(ellipse,#8ed0ff 0%,#4aa8ff 60%,#2a86e0 100%);opacity:0;z-index:44"></div>')
    st.set("#puddle", {"scale": 0}, 0)
    st.tw("#puddle", {"opacity": 0.9, "scale": 1, "duration": 0.4, "ease": "back.out(2)"}, T[a]["start"] - 0.4)
    st.tw("#puddle", {"opacity": 0, "scale": 0.4, "duration": 0.4}, T[a + 3]["end"] + 0.3)
    for tok, t in c.wtimes(a, a + 2, "splish", "splash", "splosh", "puddles"):
        st.hop("biscuit", t - 0.25, 90, 0.42)
        splash(c, c.CX, t + 0.15, 1.3)
        if tok != "puddles":
            c.popword(tok.upper() + "!", t, HL.get(tok, WATER))
    for _, t in c.wtimes(a + 3, a + 3, "wash"):
        st.wiggle("biscuit", t - 0.1, t + 0.3, 0.1)
        c.burst(c.CX, feet_y(c) - 140, "#ffffff", t, 140, 8)
        c.popword("WASH!", t, "#20b8d8")
    for _, t in c.wtimes(a + 3, a + 3, "muddy"):
        c.popword("MUDDY!", t, "#8a5a34")


def v_twirl(c, a):
    st, T = c.st, c.T
    c.feature([("mo", c.CX)], T[a]["start"], T[a + 3]["end"])
    st.sing("mo", c.words_of(a, a + 3))
    for tok, t in c.wtimes(a, a + 3, "twirl", "whirl", "round"):
        st.spin("mo", t - 0.1, 0.55)
        c.burst(c.CX, c.L["H"] * (0.55 if c.layout == "h" else 0.7), "#a259ff", t + 0.2, 160, 8)
        if tok != "round":
            c.popword(tok.upper() + "!", t, HL[tok])
    for tok, t in c.wtimes(a + 3, a + 3, "round"):
        for n in c.people:
            if n != "mo":
                st.spin(n, t - 0.1, 0.6)


def v_rainbow(c, a):
    st, T = c.st, c.T
    c.feature([("mom", c.CX - 100), ("grandpa", c.CX + 120)], T[a]["start"], T[a + 3]["end"])
    if c.layout == "h":   # the kids step aside so the pair doesn't hide them
        st.set("#c-mo", {"zIndex": 32}, T[a]["start"] - 1.3)
        st.set("#c-mo", {"zIndex": 15}, T[a + 3]["end"] + 1.0)
        for n, dx in (("zara", -130), ("biscuit", -100), ("mo", 110), ("dad", 230)):
            st.tw(f"#c-{n}", {"x": dx, "duration": 0.8, "ease": "power2.inOut"}, T[a]["start"] - 1.3)
            st.walk_legs(n, T[a]["start"] - 1.3, T[a]["start"] - 0.5, 0.22)
            st.tw(f"#c-{n}", {"x": 0, "duration": 0.8, "ease": "power2.inOut"}, T[a + 3]["end"] + 0.1)
    st.sing("mom", c.words_of(a, a + 3))
    st.sing("grandpa", c.words_of(a, a + 3))
    t0 = T[a]["start"] - 1.0
    st.tw("#greysky", {"opacity": 0, "duration": 1.6}, t0)
    st.tw("#raincl", {"y": -460, "duration": 2.0, "ease": "power2.in"}, t0)
    st.tw("#rainbow", {"opacity": 1, "duration": 1.4}, T[a]["start"] - 0.2)
    looks = [t for _, t in c.wtimes(a, a + 3, "look")]
    c.point_runs("mom", looks, "l")
    c.point_runs("grandpa", looks, "r")
    for t in looks:
        c.popword("LOOK!", t, HL["look"])
    for _, t in c.wtimes(a + 1, a + 1, "rainbow"):
        c.popword("RAINBOW!", t, HL["rainbow"], center=True, hold=0.9)
        for n in c.people:
            st.hop(n, t, 80, 0.5)
    for n in c.people:
        st.tw(f"#c-{n} .{fs.PFX[n]}-pupils", {"y": -7, "duration": 0.3}, T[a]["start"])
        st.tw(f"#c-{n} .{fs.PFX[n]}-pupils", {"y": 0, "duration": 0.3}, T[a + 3]["end"])


def chorus(c, a):
    st, T = c.st, c.T
    t0, t1 = T[a]["start"] - 0.2, T[a + 3]["end"] + 0.2
    rainy = a < 26
    for n in c.people:
        st.sing(n, c.words_of(a, a + 3))
    s, e = T[a]["start"], T[a]["end"]
    for n in c.humans:   # palms up to the rain
        st.point(n, "r", s - 0.3, -150 if n in fs.KIDS else -125, e - s)
        st.point(n, "l", s - 0.3, -30 if n in fs.KIDS else -55, e - s)
    st.wiggle("biscuit", s, e, 0.25)
    for tok, t in c.wtimes(a + 1, a + 1, "splish", "splash", "down"):
        for n in c.people:
            st.hop(n, t - 0.2, 70, 0.45)
            splash(c, c.slots[n], t + 0.1, 0.7)
        if tok != "down":
            c.popword(tok.upper() + "!", t, WATER)
    for tok, t in c.wtimes(a + 2, a + 2, "grey", "blue"):
        c.popword(tok.upper() + "!", t, HL[tok])
        if rainy and tok == "blue":
            st.tw("#greysky", {"opacity": 0.25, "duration": 0.3}, t)
            st.tw("#greysky", {"opacity": 1, "duration": 0.8}, t + 1.0)
    s, e = T[a + 3]["start"], T[a + 3]["end"]
    for n in c.people:
        st.dance(n, s - 0.1, e + 0.2, c.beat)
    st.camera(t0, 1.04 if c.layout == "h" else 1.0, 8 if c.layout == "h" else 0, 0, (t1 - t0) / 2, "sine.inOut")
    st.camera(t0 + (t1 - t0) / 2, 1.0, 0, 0, (t1 - t0) / 2, "sine.inOut")


def outro(c, a):
    st, T = c.st, c.T
    for tok, t in c.wtimes(a, a + 1, "drip", "drop", "splish", "splash", "twirl", "dash"):
        for n in c.people:
            if tok in ("splish", "splash"):
                st.hop(n, t - 0.2, 60, 0.42)
            elif tok == "twirl":
                st.spin(n, t - 0.1, 0.6)
            elif tok == "dash":
                st.tw(f"#c-{n}", {"x": 30, "duration": 0.2, "yoyo": True, "repeat": 1}, t)
        if tok in HL:
            c.popword(tok.upper() + "!", t, HL[tok])
    gx, gy, gr = c.L["sun"]
    c.extra_ui.append(f'<div class="abs" id="sunglow" style="left:{gx - gr * 1.5:.0f}px;top:{gy - gr * 1.5:.0f}px;width:{gr * 3:.0f}px;height:{gr * 3:.0f}px;'
                      f'border-radius:50%;background:radial-gradient(circle,rgba(255,230,90,.85) 30%,rgba(255,200,0,0) 70%);opacity:0;z-index:2"></div>')
    for _, t in c.wtimes(a + 2, a + 2, "sun"):
        st.tw("#sunglow", {"opacity": 1, "scale": 1.3, "duration": 0.3}, t)
        st.tw("#sunglow", {"opacity": 0, "scale": 1, "duration": 1.2}, t + 0.6)
        c.popword("SUNNY!", t, HL["sun"], center=True)


def after(c):
    T = c.T
    if c.short:
        rain_layer(c, T[2]["start"] - 0.6, c.D + 1)
    else:
        rain_layer(c, T[2]["start"] - 0.6, T[26]["start"] - 1.0)


SPEC = dict(
    folder=os.path.join(ROOT, "videos", "2026-11-30 - Pitter Patter Rain"),
    out=os.path.join(ROOT, "cartoon3d", "pitterrain"),
    title="Pitter Patter Rain!", theme="rain", bpm=106, highlight=HL, seed=41, title_v=120,
    slots={"h": {"mom": 330, "biscuit": 540, "zara": 740, "mo": 1200, "dad": 1400, "grandpa": 1600}},
    intro=intro, verses=[v_drip, v_umbrella, v_puddle, v_twirl, v_rainbow], chorus=chorus, outro=outro, after=after,
    css=""".drop{width:7px;height:40px;border-radius:4px;background:linear-gradient(rgba(200,230,255,0),rgba(90,170,255,1))}""",
)

if __name__ == "__main__":
    fs.cli(SPEC)
