"""'Move With Me!' (2D family action song). Builds the Hyperframes project from the song's word timings.

    python cartoon/move_with_me.py        # needs videos/2026-11-29 - Move With Me/{song.wav, words.json, lyrics.txt}
    (then: cd cartoon3d/movewithme && npx hyperframes@0.9.40 render)
Video script (one action per sung word; see song_brief.md section E):
  intro    title card on the instrumental, the family walks in; Mo steps up, waves, counts 1-2-3 with hops
  verse 1  Mo (camera pushes in) claps on every "clap", claps up high on "high"; everyone copies
  chorus   whole family dances in a line, everyone hops on "whee"
  verse 2  Grandpa stomps on every "stomp" (camera shakes), "up and down" are stomps too
  verse 3  Biscuit wags his tail, wiggles left on "left" and right on "right"
  verse 4  Zara hops on every "jump" and on "up"
  verse 5  Mom and Dad step up together and spin on every "spin" and "round"
  outro    each move by its owner on its word, everyone waves goodbye, big hop on "again", bye card
"""
import json, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import make_video as mv  # noqa: E402
from rig2d import Stage, HUMAN  # noqa: E402
import scene2d  # noqa: E402

F = os.path.join(ROOT, "videos", "2026-11-29 - Move With Me")
OUT = os.environ.get("MWM_OUT", os.path.join(ROOT, "cartoon3d", "movewithme"))
rnd = random.Random(11)
ZOOM = 1.12   # camera push-in: keeps the whole line (Mo far left, Biscuit far right) in frame
FONT = os.path.join(ROOT, "assets", "fonts", "Fredoka.ttf")   # SIL Open Font License (assets/fonts/Fredoka-OFL.txt)

# "h" = the YouTube video (1920x1080, one line of six); "v" = the vertical Short (1080x1920, two rows)
LAYOUTS = {
    "h": dict(W=1920, H=1080, unit=360, ground=945, cx=960, zoom=ZOOM, cam_y=40, cam=(960, 700), crop=None,
              slots={"mo": 310, "zara": 510, "mom": 710, "dad": 1215, "grandpa": 1430, "biscuit": 1630},
              rowy={}, pop_dx=(470, 70), pop_y=(170, 175)),
    "v": dict(W=1080, H=1920, unit=470, ground=1810, cx=540, zoom=1.0, cam_y=0, cam=(540, 1350), crop="1170 0 607.5 1080",
              slots={"mo": 160, "biscuit": 360, "zara": 930, "mom": 210, "dad": 540, "grandpa": 870},
              rowy={"mom": -190, "dad": -190, "grandpa": -190}, pop_dx=(290, 40), pop_y=(300, 0)),
}


def main(layout="h", t_end=None, out=None, audio_path=None):
    L = LAYOUTS[layout]
    out = out or OUT
    CX = L["cx"]
    lines = mv.lyric_lines(open(os.path.join(F, "lyrics.txt"), encoding="utf-8").read())
    words = json.load(open(os.path.join(F, "words.json"), encoding="utf-8"))
    song = os.path.join(F, "song.wav")
    D = mv.probe_duration(song)
    T = mv.time_lines(lines, words, D)
    if t_end:   # the Short: same choreography, cut at t_end, with its own trimmed song
        D, song = t_end, audio_path
    assert len(T) == 38, len(T)
    bj = os.path.join(OUT, "beats", "assets", "song.wav.json")
    beat, b0 = 60 / 112, 0.0
    if os.path.exists(bj):
        bt = [b["time"] for b in json.load(open(bj))["beats"]]
        b0 = bt[0] if bt else 0.0
        gaps = sorted(b - a for a, b in zip(bt, bt[1:]))
        if gaps:
            beat = gaps[len(gaps) // 2]
    first, last = T[0]["start"], T[-1]["end"]
    end_card = min(D - 3.0, last + 0.8)

    st = Stage(D, unit_px=L["unit"], ground_y=L["ground"], width=L["W"], height=L["H"], cam_origin=L["cam"])
    scene2d.add_to(st, crop=L["crop"])
    slots = L["slots"]
    rowy = L["rowy"]
    for n, x in slots.items():
        st.add(n, x, z=(8 if n in rowy else 10) + (5 if n in ("mo", "zara", "biscuit") else 0), hidden=True, y=rowy.get(n, 0))
    people = list(slots)
    humans = [n for n in people if n != "biscuit"]

    def sec(a, b):
        return T[a:b + 1]

    def wtimes(a, b, *toks):
        out = []
        for ln in sec(a, b):
            for w in ln["words"]:
                tk = mv.tokens(w["w"])
                if tk and tk[0] in toks:
                    out.append((tk[0], w["s"]))
        return out

    def words_of(a, b):
        return [w for ln in sec(a, b) for w in ln["words"]]

    # ---------------- feature: step forward to the centre (camera pushes in), then back to the line
    def feature(names_x, t0, t1, cam=1.22):
        t0 = max(t0, ready + 0.9 if walk_in else 0.9)
        for n, x in names_x:
            st.set(f"#c-{n}", {"zIndex": 40}, t0 - 0.9)
            st.tw(f"#c-{n}", {"x": x - slots[n], "scale": 1.18, "transformOrigin": "50% 100%", "duration": 0.85, "ease": "power2.inOut"}, t0 - 0.9)
            if n in rowy:   # back row steps down to the front
                st.tw(f"#c-{n}", {"marginTop": -rowy[n], "duration": 0.85, "ease": "power2.inOut"}, t0 - 0.9)
                st.tw(f"#c-{n}", {"marginTop": 0, "duration": 0.8, "ease": "power2.inOut"}, t1 + 0.1)
            st.walk_legs(n, t0 - 0.9, t0 - 0.05, 0.22)
            st.tw(f"#c-{n}", {"x": 0, "scale": 1, "duration": 0.8, "ease": "power2.inOut"}, t1 + 0.1)
            st.walk_legs(n, t1 + 0.1, t1 + 0.9, 0.22)
            st.set(f"#c-{n}", {"zIndex": 15}, t1 + 0.9)
        st.camera(t0 - 0.9, cam, L["cam_y"], 0, 1.0)
        st.camera(t1 + 0.1, 1.0, 0, 0, 0.9)
        stars = [n for n, _ in names_x]
        for n in people:   # everyone else watches the singer
            if n not in stars:
                st.look(n, t0 - 0.6, 7 if slots[n] < CX else -7, 0.3)
                st.look(n, t1 + 0.2, 0, 0.3)

    # ---------------- pop-up action words (outside the camera)
    pops = []

    def popword(text, t, col):
        i = len(pops)
        side = -1 if i % 2 == 0 else 1
        x = CX + side * (L["pop_dx"][0] + (i % 3) * L["pop_dx"][1])
        y = L["pop_y"][0] + ((i // 2) % 2) * L["pop_y"][1]
        pops.append(f'<div class="abs pop" id="pw{i}" style="left:{x:.0f}px;top:{y:.0f}px;color:{col}">{text}</div>')
        st.set(f"#pw{i}", {"opacity": 1, "scale": 0, "rotation": side * rnd.uniform(6, 14)}, t - 0.02)
        st.tw(f"#pw{i}", {"scale": 1, "duration": 0.22, "ease": "back.out(3)"}, t)
        st.tw(f"#pw{i}", {"scale": 0.2, "opacity": 0, "duration": 0.2, "ease": "power2.in"}, t + 0.42)

    # ---------------- intro
    st.overlay('<div class="abs" id="title"><div>' + "".join(f'<span>{c if c != " " else "&nbsp;"}</span>' for c in "Move With Me!") + '</div></div>', ui=True)
    st.set("#title span", {"y": -420, "opacity": 0}, 0)
    st.tw("#title span", {"y": 0, "opacity": 1, "duration": 0.75, "ease": "bounce.out", "stagger": 0.05}, 0.4)
    for i in range(int(max(1, (first - 2.0) / 1.0))):
        st.tw("#title", {"scale": 1.06 if i % 2 == 0 else 1, "duration": 0.5, "ease": "sine.inOut"}, 1.6 + i * 1.0)
    st.tw("#title", {"scale": 0.2, "opacity": 0, "duration": 0.45, "ease": "back.in(1.6)"}, max(2.8, first - 1.4) if first >= 6 else 3.2)
    walk_in = first >= 6.0
    if walk_in:
        order = ["mo", "zara", "biscuit", "mom", "dad", "grandpa"]
        for i, n in enumerate(order):
            st.enter(n, 0.6 + i * 0.45, frm="left" if slots[n] < CX else "right", dur=1.7)
        ready = 5.6
    else:   # singing starts at once: open on the family already in the garden, Mo front and centre
        for n in people:
            st.set(f"#c-{n}", {"opacity": 1}, 0)
        st.set("#fade", {"opacity": 1}, 0)
        st.tw("#fade", {"opacity": 0, "duration": 0.5}, 0.05)
        ready = 0.0
        st.set("#title", {"y": -120, "scale": 0.62}, 0)
    for n in people:
        st.blinks(n, 0, D - 1)
        st.bob(n, b0 + beat * max(0, round((3.5 - b0) / beat)), end_card, beat, 4)
    scene2d.animate(st, D, beat)

    # lines 0-1 intro + 2-5 verse 1: Mo
    v1_end = T[5]["end"]
    if walk_in:
        feature([("mo", CX)], first, v1_end, L["zoom"])
    else:
        st.set("#c-mo", {"x": CX - slots["mo"], "scale": 1.18, "transformOrigin": "50% 100%", "zIndex": 40}, 0)
        st.camera(0, L["zoom"], L["cam_y"], 0, 0.01)
        st.tw("#c-mo", {"x": 0, "scale": 1, "duration": 0.8, "ease": "power2.inOut"}, v1_end + 0.1)
        st.walk_legs("mo", v1_end + 0.1, v1_end + 0.9, 0.22)
        st.set("#c-mo", {"zIndex": 15}, v1_end + 0.9)
        st.camera(v1_end + 0.1, 1.0, 0, 0, 0.9)
    st.wave("mo", T[0]["start"], max(1.6, T[0]["end"] - T[0]["start"] + 0.3))
    nums = {"one": "1", "two": "2", "three": "3"}
    for tok, t in wtimes(1, 1, "one", "two", "three"):
        popword(nums[tok], t, ["#ff5a5f", "#ffb400", "#3ec300"][int(nums[tok]) - 1])
        st.hop("mo", t, 60, 0.4)
    st.sing("mo", words_of(0, 5))
    # claps: "clap them high" -> up high, "clap them low" -> down low, the rest in front of the chest
    items = []
    for li in range(2, 6):
        cl = [t for tok, t in wtimes(li, li, "clap")]
        if li == 4 and len(cl) >= 2:
            items += [(cl[0], "high"), (cl[1], "low")] + [(t, "mid") for t in cl[2:]]
        else:
            items += [(t, "mid") for t in cl]
    if items:
        for n in humans + ["biscuit"]:
            st.clap_seq(n, items)
        for t, kind in items:
            popword({"high": "HIGH!", "low": "LOW!"}.get(kind, "CLAP!"), t, "#ff6a00")

    def chorus(a):
        t0, t1 = T[a]["start"] - 0.2, T[a + 3]["end"] + 0.2
        for n in people:
            st.dance(n, t0, t1, beat)
            st.sing(n, words_of(a, a + 3))
        for tok, t in wtimes(a, a + 3, "whee"):
            for n in people:
                st.hop(n, t, 110, 0.55)
            popword("WHEE!", t, "#a259ff")
        st.camera(t0, 1.05 if layout == "h" else 1.0, 10 if layout == "h" else 0, 0, (t1 - t0) / 2, "sine.inOut")
        st.camera(t0 + (t1 - t0) / 2, 1.0, 0, 0, (t1 - t0) / 2, "sine.inOut")

    chorus(6)

    # verse 2: Grandpa stomps
    feature([("grandpa", CX)], T[10]["start"], T[13]["end"], L["zoom"])
    st.sing("grandpa", words_of(10, 13))
    for k, (tok, t) in enumerate(wtimes(10, 13, "stomp", "up", "down")):
        st.stomp("grandpa", t - 0.2, "r" if k % 2 == 0 else "l")
        for n in humans:
            if n != "grandpa":
                st.stomp(n, t - 0.2, "l" if k % 2 == 0 else "r")
        st.tw("#cam", {"x": 6, "duration": 0.05}, t + 0.06)
        st.tw("#cam", {"x": -5, "duration": 0.05}, t + 0.11)
        st.tw("#cam", {"x": 0, "duration": 0.08}, t + 0.16)
        if tok == "stomp":
            popword("STOMP!", t, "#8a4a2a")

    # verse 3: Biscuit wags
    feature([("biscuit", CX)], T[14]["start"], T[17]["end"], L["zoom"])
    st.sing("biscuit", words_of(14, 17))
    st.wag("biscuit", T[14]["start"], T[17]["end"], 0.14)
    for tok, t in wtimes(14, 17, "wag", "left", "right"):
        ang = -9 if tok == "left" else 9 if tok == "right" else rnd.choice([-6, 6])
        for n in people:
            st.tw(f"#c-{n} svg", {"rotation": ang, "transformOrigin": "50% 100%", "duration": 0.15, "ease": "power2.out"}, t)
            st.tw(f"#c-{n} svg", {"rotation": 0, "duration": 0.25, "ease": "power2.inOut"}, t + 0.3)
        if tok == "wag":
            popword("WAG!", t, "#c98a3a")

    chorus(18)

    # verse 4: Zara jumps
    feature([("zara", CX)], T[22]["start"], T[25]["end"], L["zoom"])
    st.sing("zara", words_of(22, 25))
    for tok, t in wtimes(22, 25, "jump", "up"):
        st.hop("zara", t - 0.1, 140, 0.5)
        for n in people:
            if n != "zara":
                st.hop(n, t - 0.1, 50, 0.45)
        if tok == "jump":
            popword("JUMP!", t, "#3ec300")

    # verse 5: Mom and Dad spin
    feature([("mom", CX - 120), ("dad", CX + 120)], T[26]["start"], T[29]["end"], L["zoom"])
    st.sing("mom", words_of(26, 29))
    st.sing("dad", words_of(26, 29))
    for tok, t in wtimes(26, 29, "spin", "round"):
        st.spin("mom", t - 0.05, 0.5)
        st.spin("dad", t - 0.05, 0.5)
        for n in ("mo", "zara", "biscuit", "grandpa"):
            st.tw(f"#c-{n} svg", {"rotation": 5, "transformOrigin": "50% 100%", "duration": 0.2}, t)
            st.tw(f"#c-{n} svg", {"rotation": 0, "duration": 0.2}, t + 0.25)
        if tok == "spin":
            popword("SPIN!", t, "#1fa2ff")

    chorus(30)

    # outro
    for n in people:
        st.sing(n, words_of(34, 37))
    for tok, t in wtimes(34, 34, "clap", "stomp", "wag", "jump"):
        if tok == "clap":
            st.clap("mo", t - 0.4, [t])
        elif tok == "stomp":
            st.stomp("grandpa", t - 0.2)
        elif tok == "wag":
            st.wag("biscuit", t - 0.1, t + 0.8)
        elif tok == "jump":
            st.hop("zara", t - 0.1, 120)
        popword(tok.upper() + "!", t, {"clap": "#ff6a00", "stomp": "#8a4a2a", "wag": "#c98a3a", "jump": "#3ec300"}[tok])
    for tok, t in wtimes(35, 35, "spin"):
        st.spin("mom", t, 0.6)
        st.spin("dad", t, 0.6)
        popword("SPIN!", t, "#1fa2ff")
    for n in humans:
        st.wave(n, T[36]["start"] - 0.2, T[36]["end"] - T[36]["start"] + 0.8, "r" if n != "grandpa" else "l")
    st.wag("biscuit", T[36]["start"], T[37]["end"] + 1.5)
    for tok, t in wtimes(37, 37, "again"):
        for n in people:
            st.hop(n, t, 130, 0.6)
    # bye card + confetti
    if t_end:   # the Short ends on a call to the full song
        end_card = D - 2.6
        st.overlay('<div class="abs" id="bye">Watch the<br>full song!</div>', ui=True)
        st.tw(".cap", {"opacity": 0, "duration": 0.2}, end_card - 0.2)
    else:
        st.overlay('<div class="abs" id="bye">Bye bye, friends!</div>', ui=True)
    st.set("#bye", {"scale": 0, "opacity": 1}, 0)
    st.tw("#bye", {"scale": 1, "duration": 0.6, "ease": "back.out(2)"}, end_card)
    for i in range(40):
        c = ["#ff5a5f", "#ffb400", "#3ec300", "#1fa2ff", "#a259ff", "#ff7ac6"][i % 6]
        st.overlay(f'<div class="abs confetti" id="cf{i}" style="background:{c};left:{rnd.randint(40, L["W"] - 40)}px"></div>', ui=True)
        st.tw(f"#cf{i}", {"y": L["H"] + 170, "rotation": rnd.randint(200, 720), "x": rnd.randint(-120, 120), "duration": rnd.uniform(2.4, 3.6), "ease": "none"},
              end_card - 0.1 + rnd.uniform(0, 1.2))
    st.tw("#fade", {"opacity": 1, "duration": 0.6 if t_end else 0.8}, D - (0.6 if t_end else 0.9))

    # ---------------- karaoke captions
    for i, ln in enumerate(T):
        ws = "".join(f'<span class="w" id="w{i}_{k}">{w}</span> ' for k, w in enumerate(ln["line"].split()))
        st.overlay(f'<div class="abs cap" id="cap{i}"><div class="pill">{ws}</div></div>', ui=True)
        s = ln["start"] - 0.25
        nxt = T[i + 1]["start"] - 0.25 if i + 1 < len(T) else ln["end"] + 1.5
        e = min(nxt, ln["end"] + 1.2)
        st.set(f"#cap{i}", {"opacity": 0}, 0)
        st.tw(f"#cap{i}", {"opacity": 1, "y": 0, "duration": 0.2, "ease": "power2.out"}, s)
        st.tw(f"#cap{i}", {"opacity": 0, "duration": 0.15}, e - 0.15)
        k = 0
        for j, w in enumerate(ln["line"].split()):
            tk = mv.tokens(w)
            if not tk:
                continue
            st.tw(f"#w{i}_{j}", {"color": "#ff6a00", "scale": 1.12, "duration": 0.08}, ln["words"][min(k, len(ln["words"]) - 1)]["s"])
            st.tw(f"#w{i}_{j}", {"scale": 1, "duration": 0.2}, ln["words"][min(k, len(ln["words"]) - 1)]["s"] + 0.1)
            k += len(tk)
    for p in pops:
        st.overlay(p, ui=True)

    if layout == "h":
        css = """
#title{left:0;top:250px;width:1920px;text-align:center;z-index:50;font-family:Rounded,sans-serif;font-size:170px;font-weight:700;color:#fff;
 -webkit-text-stroke:12px #ff6a00;paint-order:stroke fill;text-shadow:0 14px 0 rgba(0,0,0,.15)}
#title span{display:inline-block}
.pop{z-index:55;font-family:Rounded,sans-serif;font-size:96px;font-weight:700;-webkit-text-stroke:9px #fff;paint-order:stroke fill;
 text-shadow:0 8px 0 rgba(0,0,0,.18);opacity:0;transform:translate(-50%,-50%)}
.cap{left:0;width:1920px;bottom:34px;text-align:center;z-index:60}
.pill{display:inline-block;background:rgba(255,255,255,.93);border-radius:60px;padding:14px 46px;box-shadow:0 8px 0 rgba(0,0,0,.12);
 font-family:Rounded,sans-serif;font-size:66px;font-weight:700;color:#3a2a6a}
.w{display:inline-block}
#bye{left:0;top:330px;width:1920px;text-align:center;z-index:70;font-family:Rounded,sans-serif;font-size:150px;font-weight:700;color:#fff;
 -webkit-text-stroke:12px #ff5a8a;paint-order:stroke fill}
.confetti{top:-60px;width:22px;height:30px;border-radius:5px;z-index:65}
"""
    else:   # vertical Short: title up top, captions in the sky above the family, clear of the Shorts buttons
        css = """
#title{left:0;top:150px;width:1080px;text-align:center;z-index:50;font-family:Rounded,sans-serif;font-size:150px;font-weight:700;color:#fff;
 -webkit-text-stroke:11px #ff6a00;paint-order:stroke fill;text-shadow:0 12px 0 rgba(0,0,0,.15);line-height:1}
#title span{display:inline-block}
.pop{z-index:55;font-family:Rounded,sans-serif;font-size:100px;font-weight:700;-webkit-text-stroke:9px #fff;paint-order:stroke fill;
 text-shadow:0 8px 0 rgba(0,0,0,.18);opacity:0;transform:translate(-50%,-50%)}
.cap{left:40px;width:1000px;top:450px;text-align:center;z-index:60}
.pill{display:inline-block;background:rgba(255,255,255,.94);border-radius:50px;padding:16px 38px;box-shadow:0 8px 0 rgba(0,0,0,.12);
 font-family:Rounded,sans-serif;font-size:74px;font-weight:700;color:#3a2a6a;line-height:1.15}
.w{display:inline-block}
#bye{left:0;top:330px;width:1080px;text-align:center;z-index:70;font-family:Rounded,sans-serif;font-size:140px;font-weight:700;color:#fff;
 -webkit-text-stroke:12px #ff5a8a;paint-order:stroke fill;line-height:1.05}
.confetti{top:-60px;width:24px;height:32px;border-radius:5px;z-index:65}
"""
    n = st.write(out, "Move With Me!", audio=song, extra_css=css, fonts_from=FONT)
    print(f"built {D:.1f} s, beat {beat:.3f}, first line {first:.1f} s, tweens {n}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "short":
        # vertical 1080x1920 Short of the opening + first chorus, song trimmed with a soft fade
        import subprocess
        t_end = float(sys.argv[2]) if len(sys.argv) > 2 else 38.5
        short_wav = os.path.join(F, "short.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(F, "song.wav"), "-t", f"{t_end:.2f}",
                        "-af", f"afade=t=out:st={t_end - 1.6:.2f}:d=1.6", short_wav], check=True)
        main("v", t_end, os.path.join(ROOT, "cartoon3d", "movewithme_short"), short_wav)
    else:
        main()
