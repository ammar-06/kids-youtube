"""Shared engine for the 38-line family songs (intro 2, then verse / chorus / verse / verse / chorus / verse / verse /
chorus / outro of 4 lines each). A song module gives a SPEC with its verse actions; this builds the Hyperframes
project for the YouTube video ("h", 1920x1080) or the vertical Short ("v", 1080x1920, intro + verse 1 + chorus).

Line index map: 0-1 intro | 2-5 verse 1 (Mo) | 6-9 chorus | 10-13 verse 2 (Grandpa) | 14-17 verse 3 (Biscuit)
                18-21 chorus | 22-25 verse 4 (Zara) | 26-29 verse 5 (Mom + Dad) | 30-33 chorus | 34-37 outro
"""
import json, math, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import make_video as mv  # noqa: E402
from rig2d import Stage, CAST, HANDS, BODY_CX, ARM_LOOK, HAND_R, HEAD_C  # noqa: E402
import scene2d  # noqa: E402
import scenes_more  # noqa: E402

FONT = os.path.join(ROOT, "assets", "fonts", "Fredoka.ttf")   # SIL Open Font License
PFX = {"mo": "mo", "zara": "zr", "mom": "mm", "dad": "dd", "grandpa": "gp", "biscuit": "bs"}
KIDS = ("mo", "zara")
RAINBOW = ["#ff3b3b", "#ff8a00", "#ffbf00", "#2fb84a", "#1f8fff", "#a259ff"]

LAYOUTS = {
    "h": dict(W=1920, H=1080, unit=360, ground=945, cx=960, zoom=1.12, cam_y=40, cam=(960, 700), crop=None,
              slots={"mo": 310, "zara": 510, "mom": 710, "dad": 1215, "grandpa": 1430, "biscuit": 1630},
              rowy={}, pop_dx=(520, 60), pop_y=(200, 170), spot=(960, 290), spot_r=150, sun=(1730, 150, 86)),
    "v": dict(W=1080, H=1920, unit=470, ground=1810, cx=540, zoom=1.0, cam_y=0, cam=(540, 1350), crop="1170 0 607.5 1080",
              slots={"mo": 160, "biscuit": 360, "zara": 930, "mom": 210, "dad": 540, "grandpa": 870},
              rowy={"mom": -190, "dad": -190, "grandpa": -190}, pop_dx=(300, 40), pop_y=(330, 0), spot=(540, 290), spot_r=125,
              sun=(995, 267, 153)),
}

# body landmarks in each character's own viewBox: nose, ears (r, l), tummy, head top
BODY = {
    "mo": dict(nose=(200, 250), ear_r=(74, 232), ear_l=(326, 232), tummy=(200, 450), head=(200, 70)),
    "zara": dict(nose=(200, 252), ear_r=(82, 236), ear_l=(318, 236), tummy=(200, 460), head=(200, 96)),
    "mom": dict(nose=(200, 192), ear_r=(114, 168), ear_l=(286, 168), tummy=(200, 460), head=(200, 52)),
    "dad": dict(nose=(200, 196), ear_r=(112, 172), ear_l=(288, 172), tummy=(200, 470), head=(200, 58)),
    "grandpa": dict(nose=(240, 266), ear_r=(102, 250), ear_l=(378, 250), tummy=(240, 600), head=(240, 40)),
    "biscuit": dict(nose=(210, 192), ear_r=(74, 150), ear_l=(346, 150), tummy=(210, 430), head=(210, 54)),
}


class Ctx:
    """everything a song's verse functions need"""
    pass


def build(spec, layout="h", short=False):
    L = LAYOUTS[layout]
    CX = L["cx"]
    F = spec["folder"]
    rnd = random.Random(spec.get("seed", 13))
    lines = mv.lyric_lines(open(os.path.join(F, "lyrics.txt"), encoding="utf-8").read())
    words = json.load(open(os.path.join(F, "words.json"), encoding="utf-8"))
    song = os.path.join(F, "song.wav")
    D = mv.probe_duration(song)
    T = mv.time_lines(lines, words, D)
    assert len(T) == 38, len(T)
    out = spec["out"]
    if short:
        D = round(T[9]["end"] + 3.2, 2)
        song = os.path.join(F, "short.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(F, "song.wav"), "-t", f"{D:.2f}",
                        "-af", f"afade=t=out:st={D - 1.6:.2f}:d=1.6", song], check=True)
        out = spec["out"] + "_short"
    bj = os.path.join(spec["out"], "beats", "assets", "song.wav.json")
    beat, b0 = 60 / spec.get("bpm", 108), 0.0
    if os.path.exists(bj):
        bt = [b["time"] for b in json.load(open(bj))["beats"]]
        b0 = bt[0] if bt else 0.0
        gaps = sorted(b - a for a, b in zip(bt, bt[1:]))
        if gaps:
            beat = gaps[len(gaps) // 2]
    first, last = T[0]["start"], T[-1]["end"]
    end_card = (D - 2.6) if short else min(D - 3.0, last + 0.8)

    st = Stage(D, unit_px=L["unit"], ground_y=L["ground"], width=L["W"], height=L["H"], cam_origin=L["cam"])
    theme = spec.get("theme", "garden")
    if theme == "garden":
        scene2d.add_to(st, crop=L["crop"])
    else:
        scenes_more.add_to(st, theme, crop=scenes_more.CROPS[theme] if layout == "v" else None)
    for h in spec.get("scene_html", lambda c: [])(L):
        st.scenery(h)
    slots, rowy = dict(spec.get("slots", {}).get(layout, L["slots"])), L["rowy"]
    for n, x in slots.items():
        st.add(n, x, z=(8 if n in rowy else 10) + (5 if n in ("mo", "zara", "biscuit") else 0), y=rowy.get(n, 0))
    people = list(slots)
    humans = [n for n in people if n != "biscuit"]

    c = Ctx()
    c.st, c.T, c.L, c.CX, c.D, c.beat, c.layout, c.short, c.rnd = st, T, L, CX, D, beat, layout, short, rnd
    c.people, c.humans, c.slots = people, humans, slots

    def wtimes(a, b, *toks):
        res = []
        for ln in T[a:b + 1]:
            for w in ln["words"]:
                tk = mv.tokens(w["w"])
                if tk and (not toks or tk[0] in toks):
                    res.append((tk[0], w["s"]))
        return res

    def words_of(a, b):
        return [w for ln in T[a:b + 1] for w in ln["words"]]

    def runs(times, gap=0.9):
        res = []
        for t in times:
            if res and t - res[-1][-1] < gap:
                res[-1].append(t)
            else:
                res.append([t])
        return res
    c.wtimes, c.words_of, c.runs = wtimes, words_of, runs

    def feature(names_x, t0, t1, cam=None):
        cam = L["zoom"] if cam is None else cam
        t0 = max(t0, 1.3)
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
                st.look(n, t0 - 0.9, 7 if slots[n] < CX else -7, 0.3)
                st.look(n, t1 + 0.2, 0, 0.3)
    c.feature = feature

    pops, bursts, extra_ui = [], [], []

    def popword(text, t, col, hold=0.5, center=False):
        i = len(pops)
        side = -1 if i % 2 == 0 else 1
        x = CX if (center or len(text) > 8) else CX + side * (L["pop_dx"][0] + (i % 3) * L["pop_dx"][1])
        y = L["pop_y"][0] + ((i // 2) % 2) * L["pop_y"][1]
        pops.append(f'<div class="abs pop" id="pw{i}" style="left:{x:.0f}px;top:{y:.0f}px;color:{col}">{text}</div>')
        st.set(f"#pw{i}", {"opacity": 1, "scale": 0, "rotation": side * rnd.uniform(6, 14)}, t - 0.02)
        st.tw(f"#pw{i}", {"scale": 1, "duration": 0.22, "ease": "back.out(3)"}, t)
        st.tw(f"#pw{i}", {"scale": 0.2, "opacity": 0, "duration": 0.2, "ease": "power2.in"}, t + hold)

    def burst(x, y, col, t, r=200, n=10):
        i = len(bursts)
        bursts.append("".join(f'<div class="abs dot" id="bd{i}_{k}" style="left:{x - 14:.0f}px;top:{y - 14:.0f}px;background:{col}"></div>' for k in range(n)))
        for k in range(n):
            a = k / n * 2 * math.pi + rnd.uniform(-0.2, 0.2)
            rr = r * rnd.uniform(0.7, 1.1)
            st.set(f"#bd{i}_{k}", {"x": 0, "y": 0, "scale": 1, "opacity": 1}, t - 0.01)
            st.tw(f"#bd{i}_{k}", {"x": math.cos(a) * rr, "y": math.sin(a) * rr, "scale": 0.3, "opacity": 0, "duration": 0.55, "ease": "power2.out"}, t)
    c.popword, c.burst, c.extra_ui = popword, burst, extra_ui

    props = []

    def make_prop(pid, svg, x=None, y=None, r=None):
        x = L["spot"][0] if x is None else x
        y = L["spot"][1] if y is None else y
        r = L["spot_r"] if r is None else r
        props.append(f'<div class="abs prop" id="pr-{pid}" style="left:{x - r:.0f}px;top:{y - r:.0f}px;width:{2 * r:.0f}px;height:{2 * r:.0f}px">{svg}</div>')
        st.set(f"#pr-{pid}", {"scale": 0, "opacity": 1}, 0)

    def show_prop(pid, t0, t1, hits=(), col="#ff6a00", sc=1.0, float_=True, burst_r=None, at=None):
        st.tw(f"#pr-{pid}", {"scale": sc, "rotation": 0, "duration": 0.45, "ease": "back.out(2.2)"}, t0)
        k = 0
        t = t0 + 0.5
        while float_ and t1 is not None and t < t1 - 0.6:
            st.tw(f"#pr-{pid}", {"y": -14 if k % 2 == 0 else 0, "duration": beat, "ease": "sine.inOut"}, t)
            t += beat
            k += 1
        for h in hits:
            st.tw(f"#pr-{pid}", {"scaleX": 1.18 * sc, "scaleY": 0.88 * sc, "duration": 0.08}, h - 0.02)
            st.tw(f"#pr-{pid}", {"scaleX": sc, "scaleY": sc, "duration": 0.3, "ease": "elastic.out(1, 0.4)"}, h + 0.06)
            if at:
                burst(at[0], at[1], col, h, burst_r or 160)
        if t1 is not None:
            st.tw(f"#pr-{pid}", {"scale": 0, "rotation": 25, "duration": 0.3, "ease": "back.in(2)"}, t1)
            st.set(f"#pr-{pid}", {"rotation": 0, "y": 0}, t1 + 0.32)
    c.make_prop, c.show_prop = make_prop, show_prop

    def point_runs(n, times, side0="r"):
        for k, rr in enumerate(runs(times)):
            side = side0 if k % 2 == 0 else ("l" if side0 == "r" else "r")
            if n in KIDS:
                st.rubber_point(n, side, rr[0] - 0.25, -125 if side == "r" else -55, rr[-1] - rr[0] + 0.35)
            else:
                st.point(n, side, rr[0] - 0.3, -112 if side == "r" else -68, rr[-1] - rr[0] + 0.45)
            if n in KIDS or n == "grandpa":
                st.rot(n, "head", -5 if side == "r" else 5, rr[0] - 0.3, 0.3)
                st.rot(n, "head", 0, rr[-1] + 0.5, 0.3)
    c.point_runs = point_runs

    # ---- rubber "touch" pose: hands go to body landmarks, drawn in front of the head
    touch_reqs = []

    def touch(n, t, hold, targets, taps=()):
        """queued; flushed at the end so overlapping touches of one character can be trimmed"""
        touch_reqs.append([n, t, hold, targets, list(taps)])

    def flush_touches():
        by = {}
        for r in touch_reqs:
            by.setdefault(r[0], []).append(r)
        for n, lst in by.items():
            lst.sort(key=lambda r: r[1])
            kept = []
            for r in lst:
                if kept and r[1] < kept[-1][1] + 0.5 + kept[-1][2] + 0.02:
                    room = r[1] - kept[-1][1] - 0.52
                    if room < 0.05:      # too close: extend the previous pose instead (same hands stay up)
                        kept[-1][2] = max(kept[-1][2], r[1] - kept[-1][1] + r[2])
                        kept[-1][4] += r[4]
                        continue
                    kept[-1][2] = room
                kept.append(r)
            for r in kept:
                _touch_emit(*r)

    def _touch_emit(n, t, hold, targets, taps=()):
        """targets = {'r': 'nose' | (x, y), 'l': ...}; taps = times the hand(s) tap (move off 14 units and back)"""
        p = CAST[n][1]
        piv = CAST[n][5]
        pts = {}
        for side in ("r", "l"):
            sx, sy = piv[f"{p}-arm-{side}"]
            ex, ey = piv[f"{p}-fore-{side}"]
            hx, hy = HANDS[n][side]
            tg = targets.get(side)
            if tg is None:
                pts[side] = None
                continue
            tx, ty = BODY[n][tg] if isinstance(tg, str) else tg
            sg = -1 if side == "r" else 1
            if tg in ("head", "ear_r", "ear_l"):
                # hands come round the sides of the head: elbow out beside the head, hand slightly to its side
                hcy, hrx = HEAD_C[n]
                cxb = BODY_CX[n]
                if tg == "head":
                    tx = cxb + sg * hrx * 0.35
                elx, ely = cxb + sg * (hrx + ARM_LOOK[n][3] * 0.9), min(sy - 10, (sy + ty) / 2 + 30)
            else:
                a1, _ = st.ik(n, side, tx, ty)
                base = math.atan2(ey - sy, ex - sx) + math.radians(a1)
                L1 = math.hypot(ex - sx, ey - sy)
                elx, ely = sx + L1 * math.cos(base), sy + L1 * math.sin(base)
            pts[side] = ((sx, sy), (elx, ely), (tx, ty), (hx, hy), (ex, ey))
        g = f"#rb-{n}"
        for side in ("r", "l"):
            if pts[side] is None:
                for k in ("o", "f", "h", "s"):
                    st.set(f"#rb-{n}-{side}-{k}", {"opacity": 0}, t)
                continue
            (sx, sy), (elx, ely), (tx, ty), (hx, hy), (ex, ey) = pts[side]
            rest = f"{sx:.1f},{sy:.1f} {ex:.1f},{ey:.1f} {hx:.1f},{hy:.1f}"
            on = f"{sx:.1f},{sy:.1f} {elx:.1f},{ely:.1f} {tx:.1f},{ty:.1f}"
            for k in ("o", "f", "h", "s"):
                st.set(f"#rb-{n}-{side}-{k}", {"opacity": 1}, t)
            for k in ("o", "f"):
                st.set(f"#rb-{n}-{side}-{k}", {"attr": {"points": rest}}, t)
                st.tw(f"#rb-{n}-{side}-{k}", {"attr": {"points": on}, "duration": 0.24, "ease": "power2.out"}, t)
                st.tw(f"#rb-{n}-{side}-{k}", {"attr": {"points": rest}, "duration": 0.24, "ease": "power2.in"}, t + 0.24 + hold)
            st.set(f"#rb-{n}-{side}-h", {"attr": {"cx": hx, "cy": hy}}, t)
            st.tw(f"#rb-{n}-{side}-h", {"attr": {"cx": tx, "cy": ty}, "duration": 0.24, "ease": "power2.out"}, t)
            for tp in taps:
                if t + 0.25 < tp - 0.1 < t + 0.24 + hold:
                    dx = (sx - tx) * 0.12
                    st.tw(f"#rb-{n}-{side}-h", {"attr": {"cx": tx + dx, "cy": ty + 10}, "duration": 0.09}, tp - 0.12)
                    st.tw(f"#rb-{n}-{side}-h", {"attr": {"cx": tx, "cy": ty}, "duration": 0.07, "ease": "power2.in"}, tp - 0.03)
            st.tw(f"#rb-{n}-{side}-h", {"attr": {"cx": hx, "cy": hy}, "duration": 0.24, "ease": "power2.in"}, t + 0.24 + hold)
            if ARM_LOOK[n][2]:
                st.set(f"#rb-{n}-{side}-s", {"attr": {"cx": sx, "cy": sy}}, t)
            st.set(f"#c-{n} .{p}-arm-{side}", {"opacity": 0}, t)
            st.set(f"#c-{n} .{p}-arm-{side}", {"opacity": 1}, t + 0.5 + hold)
        st.arms_rest(n, t - 0.18, 0.15)
        st.set(g, {"opacity": 1}, t)
        st.set(g, {"opacity": 0}, t + 0.5 + hold)
        for side in ("r", "l"):
            for k in ("o", "f", "h", "s"):
                st.set(f"#rb-{n}-{side}-{k}", {"opacity": 1}, t + 0.51 + hold)
    c.touch = touch

    def bend(n, t, hold):
        """bend down to the toes: squash + lean head + arms straight down"""
        sel = f"#c-{n} svg"
        st.tw(sel, {"scaleY": 0.8, "scaleX": 1.06, "transformOrigin": "50% 100%", "duration": 0.25, "ease": "power2.out"}, t)
        st.tw(sel, {"scaleY": 1, "scaleX": 1, "duration": 0.35, "ease": "back.out(2)"}, t + 0.25 + hold)
        st.rot(n, "head", 10, t, 0.25)
        st.rot(n, "head", 0, t + 0.25 + hold, 0.3)
        if n in HANDS:
            for side in ("r", "l"):
                st.point(n, side, t, 90 + (-12 if side == "l" else 12), hold, 0.25)
        st.tw(f"#c-{n} .{PFX[n]}-pupils", {"y": 7, "duration": 0.2}, t)
        st.tw(f"#c-{n} .{PFX[n]}-pupils", {"y": 0, "duration": 0.2}, t + 0.25 + hold)
    c.bend = bend

    # ---------------- title
    letters, j = "", 0
    for ch in spec["title"]:
        if ch == " ":
            letters += "<span>&nbsp;</span>"
        else:
            letters += f'<span style="-webkit-text-stroke-color:{RAINBOW[j % 6]}">{ch}</span>'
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
    if theme == "garden":
        scene2d.animate(st, D, beat)
    else:
        scenes_more.animate(st, theme, D, beat)

    # ---------------- song sections
    for n in people:
        st.sing(n, words_of(0, 1))
    spec["intro"](c)
    spec["verses"][0](c, 2)
    spec["chorus"](c, 6)
    if not short:
        spec["verses"][1](c, 10)
        spec["verses"][2](c, 14)
        spec["chorus"](c, 18)
        spec["verses"][3](c, 22)
        spec["verses"][4](c, 26)
        spec["chorus"](c, 30)
        for n in people:
            st.sing(n, words_of(34, 37))
        spec["outro"](c, 34)
        for n in humans:
            st.wave(n, T[37]["start"] - 0.3, T[37]["end"] - T[37]["start"] + 1.0, "r" if n != "grandpa" else "l")
        st.wag("biscuit", T[37]["start"], T[37]["end"] + 1.5)
    if "after" in spec:
        spec["after"](c)
    flush_touches()

    # ---------------- end card + confetti
    if short:
        st.overlay('<div class="abs" id="bye">Watch the<br>full song!</div>', ui=True)
        st.tw(".cap", {"opacity": 0, "duration": 0.2}, end_card - 0.2)
    else:
        st.overlay('<div class="abs" id="bye">Bye bye, friends!</div>', ui=True)
    st.set("#bye", {"scale": 0, "opacity": 1}, 0)
    st.tw("#bye", {"scale": 1, "duration": 0.6, "ease": "back.out(2)"}, end_card)
    for i in range(44):
        colr = RAINBOW[i % 6]
        st.overlay(f'<div class="abs confetti" id="cf{i}" style="background:{colr};left:{rnd.randint(40, L["W"] - 40)}px"></div>', ui=True)
        st.tw(f"#cf{i}", {"y": L["H"] + 170, "rotation": rnd.randint(200, 720), "x": rnd.randint(-120, 120),
                          "duration": rnd.uniform(2.4, 3.6), "ease": "none"}, end_card - 0.1 + rnd.uniform(0, 1.2))
    st.tw("#fade", {"opacity": 1, "duration": 0.6 if short else 0.8}, D - (0.6 if short else 0.9))

    # ---------------- karaoke captions
    hl = spec.get("highlight", {})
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
        for jj, w in enumerate(ln["line"].split()):
            tk = mv.tokens(w)
            if not tk:
                continue
            ws_ = ln["words"][min(k, len(ln["words"]) - 1)]["s"]
            colr = hl.get(tk[0], "#ff6a00")
            st.tw(f"#w{i}_{jj}", {"color": colr, "scale": 1.14 if tk[0] in hl else 1.1, "duration": 0.08}, ws_)
            st.tw(f"#w{i}_{jj}", {"scale": 1, "duration": 0.2}, ws_ + 0.1)
            k += len(tk)
    for x in props + extra_ui + bursts + pops:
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
#title{{left:0;top:150px;width:{W}px;text-align:center;z-index:50;font-family:Rounded,sans-serif;font-size:{spec.get('title_v', 132)}px;font-weight:700;color:#fff;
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
""" + spec.get("css", "")
    n = st.write(out, spec["title"], audio=song, extra_css=css, fonts_from=FONT)
    print(f"built {D:.1f} s ({'short' if short else 'main'}), beat {beat:.3f}, first line {first:.1f} s, tweens {n}")


def cli(spec):
    if len(sys.argv) > 1 and sys.argv[1] == "short":
        build(spec, "v", short=True)
    else:
        build(spec, "h")
