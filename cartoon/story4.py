"""Story engine for the four-view family: actor4 characters + the library4 moves + bgkit backgrounds.

A video is a SPEC (data): the song folder, its shots (which lyric lines, which background look, who is in it, who
sings) and cues (a word or a line that makes someone do a library move). The engine adds everything else: lip sync,
grooving to the beat and blinking when a character has nothing to do, chorus dances on the beat, pop-up words,
sound effects, karaoke captions, title, end card, the vertical Short and the thumbnail.

    python cartoon/story4.py build  <module> [h|v]     -> project folder (cartoon3d/<out>[_short])
    python cartoon/story4.py make   <module> "<N>. <Title>"   -> beats, main video, Short, thumbnail, posting sheet

SPEC keys
    folder, out, title (on screen), seed, hl {token: colour}, pop {token: text}, sfx {token: kind}
    shots: [dict(lines=(a, b), bg=(theme, time, weather, arrangement), cast=[names] or {name: x}, sing="all"|[names],
                 dance=False, steps=[step names], cues=[...], trans="iris", cam="push")]
    cues:  ("word", tokens, who, move[, kwargs])  every time one of the tokens is sung (if `who` is free)
           ("line", i, who, move[, kwargs])       at the start of lyric line i
           ("at", seconds_after_shot_start, who, move[, kwargs])
           who = name | [names] | "all" | "sing"
    short_end: last lyric line in the Short (default 9 = end of the first chorus)
    thumb: dict(bg=(...), cast=[...], text="...", moves={name: move})
    post: dict(title, desc, chapters [(line, label)], hashtags, tags, short_title, short_desc, short_tags)
"""
import difflib, importlib, json, math, os, random, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import make_video as mv  # noqa: E402
import library4  # noqa: E402
import bgkit  # noqa: E402
import sfx  # noqa: E402
import moves4  # noqa: E402
from story2d import Story  # noqa: E402
from actor4 import Actor  # noqa: E402

MOVES = library4.MOVES
from moves4_reel import TRAVEL, DIST  # noqa: E402  moves that cross the stage (they take dx)
CLEAR = 230                           # keep a travelling character this far from the next one's spot
FONT = os.path.join(ROOT, "assets", "fonts", "Fredoka.ttf")
HF = "npx --yes hyperframes@0.9.40"
RAIN = ["#ff3b3b", "#ff8a00", "#ffbf00", "#2fb84a", "#1f8fff", "#a259ff"]
CHARS = {"mo": ("mo4", 420), "zara": ("zara4", 430), "mom": ("mom4", 590), "dad": ("dad4", 600),
         "grandpa": ("grandpa4", 580), "biscuit": ("biscuit4", 330)}
KIDS = ("mo", "zara", "biscuit")
GROUND = 952
ALL6 = ["mom", "mo", "biscuit", "zara", "dad", "grandpa"]
# gestures a singer does on a line when the song gives them nothing else to do
AUTO_HUMAN = ["sing_sway", "clap", "open_arms_welcome", "nod", "heart_hands", "thumbs_up", "head_bob", "clap_proud",
              "jazz_hands", "chorus_arm_wave", "point", "hello_big", "sing", "happy_dance_small", "clap_high"]
AUTO_DOG = ["wag", "dog_happy_wiggle", "dog_head_tilt", "dog_pant", "dog_ears_perk", "dog_paws"]
DANCE_STEPS = ["step:clap+bounce", "step:vee+step_touch", "step:wave_both+sway", "step:point_up+bounce", "step:clap+side_hop",
               "step:raise_roof+bounce", "step:hips+twist", "step:pump+march", "step:cheer_alt+hop", "step:clap+heel",
               "step:swing+sway_dip", "step:clap_side+step_touch", "step:reach_sky+sway", "step:wings+bounce",
               "step:roll+march", "step:clap_high_low+bounce", "step:snap+step_touch", "step:point_side+toe_tap"]
FAST_STEPS = ["step:cheer_alt+hop", "step:clap+side_hop", "step:pump+march", "step:raise_roof+bounce", "step:point_up+bounce",
              "step:clap+bounce", "step:vee+step_touch", "step:clap_high_low+bounce", "step:roll+march"]
MOVE_SFX = {"jump": "boing", "hop": "boing", "spin": "whoosh", "twirl": "whoosh", "dog_bark": "woof", "clap": None}


def bpm_of(folder):
    m = re.search(r"(\d+)\s*bpm", open(os.path.join(folder, "style.txt"), encoding="utf-8").read())
    return int(m.group(1)) if m else 108


def as_list(who, shot, cast):
    if who == "all":
        return list(cast)
    if who == "sing":
        return list(shot["_sing"])
    if isinstance(who, str):
        return [who]
    return list(who)


def unique_ids(html, keep):
    """give a character copy its own gradient / clip ids: with shared ids every copy points at the first one, and
    once that copy's shot is hidden its clip shapes hide too (eyes go blank)"""
    ids = set(re.findall(r'id="([^"]+)"', html)) - {keep}
    suf = "_" + keep
    for i in sorted(ids, key=len, reverse=True):
        html = (html.replace(f'id="{i}"', f'id="{i}{suf}"').replace(f"url(#{i})", f"url(#{i}{suf})")
                .replace(f'href="#{i}"', f'href="#{i}{suf}"'))
    return html


def loudnorm(path, target=-12.0):
    """two-pass EBU R128 loudness to `target` LUFS, true peak -1 dB (YouTube turns loud videos down to -14 but never
    turns quiet ones up, so every video lands at the same punchy level)"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", f"loudnorm=I={target}:TP=-1:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    tmp = path[:-4] + "_ln.wav"
    af = (f"loudnorm=I={target}:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-af", af, "-ar", "48000", tmp], check=True)
    os.replace(tmp, path)
    return m["input_i"]


def split_fast(shots):
    """fast pace: every shot of 4+ lines becomes two camera angles (the same place from its next layout), hard cut
    between them on the line start"""
    out = []
    for s in shots:
        a, b = s["lines"]
        if b - a + 1 < 4:
            out.append(s)
            continue
        m = a + (b - a + 1) // 2
        th, tod, wea, arr = s["bg"]
        n_lay = bgkit.THEMES[th]["layouts"]
        out.append(dict(s, lines=(a, m - 1), _split=1))
        out.append(dict(s, lines=(m, b), bg=(th, tod, wea, (arr + 1) % n_lay), trans="cut", _split=2))
    return out


def match_phrases(extra, lines, need=0.45):
    """heard words that the line matcher left over (a repeated verse, an encore) -> caption lines: each stretch is
    matched to the lyric line it repeats; stretches that match no line get lip sync but no caption"""
    T = []
    lyr = []
    for ln in lines:
        lt = mv.tokens(ln)
        if lt and ln not in [x[0] for x in lyr]:
            lyr.append((ln, lt))
    et = [mv.tokens(w["w"])[0] for w in extra]
    i = 0
    while i < len(extra):
        best = (0.0, 0, None)
        for ln, lt in lyr:              # which lyric line is being repeated here?
            n = len(lt)
            r = difflib.SequenceMatcher(a=lt, b=et[i:i + n], autojunk=False).ratio()
            if (r, n) > best[:2]:
                best = (r, n, ln)
        cap = True
        if best[0] >= need:
            n, text = best[1], best[2]
        else:                           # not a lyric line: a short phrase of what was heard
            n = 1
            while i + n < len(extra) and n < 6 and extra[i + n]["s"] - extra[i + n - 1]["e"] < 0.6:
                n += 1
            text = " ".join(w["w"].strip() for w in extra[i:i + n])
            text = text[:1].upper() + text[1:]
            cap = False                 # Whisper's guess may be wrong: lip sync only, no caption
        p = extra[i:i + n]
        T.append({"line": text, "start": p[0]["s"], "end": p[-1]["e"], "encore": True, "cap": cap,
                  "words": [{"w": mv.tokens(w["w"])[0], "s": w["s"], "e": w["e"]} for w in p]})
        i += n
    return T


def fill_gaps(T, words, lines, gap=5.0):
    """mid-song repeats: long gaps between matched lines where Whisper heard words"""
    out = []
    for i in range(len(T) - 1):
        a, b = T[i]["end"], T[i + 1]["start"]
        if b - a <= gap:
            continue
        ws = [w for w in words if a + 0.05 < w["s"] < b - 0.05 and mv.tokens(w["w"])]
        if len(ws) >= 3:
            out.extend(match_phrases(ws, lines, 0.62))
    return out


def split_encore(T, words, lines, gap=3.0):
    """ACE-Step often sings an encore after the last lyric line (the chorus or outro again). The matcher then
    stretches the last line over it. Cut the last line at its first long gap, and turn the encore words into
    extra caption lines (phrases split at pauses / punctuation) so they get karaoke and lip sync too."""
    last = T[-1]
    ws = last["words"]
    for k in range(1, len(ws)):
        if ws[k]["s"] - ws[k - 1]["e"] > gap:
            t = ws[k - 1]["e"]
            for j in range(k, len(ws)):        # the cut-off words: right after the kept ones
                ws[j] = dict(ws[j], s=round(t, 2), e=round(t + 0.3, 2))
                t += 0.32
            last["end"] = round(t, 2)
            break
    extra = [w for w in words if w["s"] > last["end"] + 0.05 and mv.tokens(w["w"])]
    if len(extra) < 3:
        return T
    T.extend(match_phrases(extra, lines))
    return T


def place(cast):
    """x for each character: given, or spread round the middle (kids and Biscuit a little in front)"""
    if isinstance(cast, dict):
        return dict(cast)
    n = len(cast)
    gap = {1: 0, 2: 300, 3: 270, 4: 250, 5: 245, 6: 245}[n]
    x0 = 960 - gap * (n - 1) / 2
    return {c: round(x0 + i * gap) for i, c in enumerate(cast)}


class Video:
    def __init__(self, spec, layout="h", short=False):
        self.spec, self.layout, self.short = spec, layout, short
        self.V = layout == "v"
        F = spec["folder"]
        self.lines = mv.lyric_lines(open(os.path.join(F, "lyrics.txt"), encoding="utf-8").read())
        self.words = json.load(open(os.path.join(F, "words.json"), encoding="utf-8"))
        self.song = os.path.join(F, "song.wav")
        D = mv.probe_duration(self.song)
        self.T = split_encore(mv.time_lines(self.lines, self.words, D), self.words, self.lines)
        self.fill = fill_gaps(self.T, self.words, self.lines)
        self.short_end = spec.get("short_end", 9)
        if "short_end" not in spec and len(self.T) > 13 and self.T[9]["end"] + 3 < 34 and self.T[13]["end"] + 3 <= 58.5:
            self.short_end = 13                # a quick first chorus: the Short takes the next verse too
        if short:
            D = round(min(self.T[self.short_end]["end"] + 3.0, 58.5), 2)
        self.D = D
        self.rnd = random.Random(spec.get("seed", 7))
        self.out = spec["out"] + ("_short" if short else "")
        bj = os.path.join(spec["out"], "beats", "assets", "song.wav.json")
        self.beat = 60 / bpm_of(F)
        if os.path.exists(bj):
            bt = [b["time"] for b in json.load(open(bj))["beats"]]
            g = sorted(b - a for a, b in zip(bt, bt[1:]))
            if g:
                self.beat = g[len(g) // 2]
        self.sb = Story(D, layout)
        self.st = self.sb.st
        self.pops, self.sfx_ev = [], []
        self.hl = spec.get("hl", {})

    # ------------------------------------------------------------------ words
    def toks(self, a, b):
        res = []
        for ln in self.T[a:b + 1]:
            for w in ln["words"]:
                tk = mv.tokens(w["w"])
                if tk:
                    res.append((tk[0], w["s"], w["e"]))
        return res

    def cut(self, i):
        return max(0.0, self.T[i]["start"] - 0.3)

    # ------------------------------------------------------------------ screen-space bits
    def popword(self, text, t, col, hold=0.55):
        i = len(self.pops)
        side = -1 if i % 2 == 0 else 1
        if self.V:
            x, y = 540 + side * 250, 560 + (i % 2) * 90
        else:
            x, y = 960 + side * (560 + (i % 3) * 50), 190 + ((i // 2) % 2) * 150
        if len(text) > 8:
            x = (1080 if self.V else 1920) / 2
        self.pops.append(f'<div class="abs pop" id="pw{i}" style="left:{x:.0f}px;top:{y:.0f}px;color:{col}">{text}</div>')
        self.st.set(f"#pw{i}", {"opacity": 1, "scale": 0, "rotation": side * self.rnd.uniform(6, 14)}, t - 0.02)
        self.st.tw(f"#pw{i}", {"scale": 1, "duration": 0.22, "ease": "back.out(3)"}, t)
        self.st.tw(f"#pw{i}", {"scale": 0.2, "opacity": 0, "duration": 0.2, "ease": "power2.in"}, t + hold)

    def burst(self, sh, x, y, col, t, r=150, n=10, size=24):
        i = self.sb.n
        self.sb.n += 1
        self.sb.raw(sh, "".join(f'<div class="abs dot" id="bd{i}_{k}" style="left:{x - size / 2:.0f}px;top:{y - size / 2:.0f}px;width:{size}px;'
                                f'height:{size}px;background:{col}"></div>' for k in range(n)))
        for k in range(n):
            a = k / n * 2 * math.pi + self.rnd.uniform(-0.2, 0.2)
            rr = r * self.rnd.uniform(0.7, 1.1)
            self.st.set(f"#bd{i}_{k}", {"x": 0, "y": 0, "scale": 1, "opacity": 1}, t - 0.01)
            self.st.tw(f"#bd{i}_{k}", {"x": math.cos(a) * rr, "y": math.sin(a) * rr, "scale": 0.3, "opacity": 0, "duration": 0.55, "ease": "power2.out"}, t)

    # ------------------------------------------------------------------ actors
    def actor(self, sh, name, x, z, k=1.0):
        modname, h = CHARS[name]
        a = Actor(self.st, f"{name}{sh.i}", importlib.import_module(modname), x=x, ground=GROUND, height=h * k, z=z)
        a.name = name
        a.busy = []
        a.home = x
        self.sb.raw(sh, unique_ids(a.html(), a.id))
        return a

    @staticmethod
    def free(a, t0, t1):
        return all(t1 <= s or t0 >= e for s, e in a.busy)

    def do(self, a, name, t, kw=None, force=False, until=None):
        """play a library move on a (if free); returns the end time or None"""
        fn = MOVES.get(name)
        if fn is None:
            raise KeyError(name)
        if not force and not self.free(a, t, t + 0.6):
            return None
        if name in TRAVEL and "dx" not in (kw or {}):
            kw = dict(kw or {}, dx=self.travel_dx(a, name))
        try:
            t1 = fn(a, t, **(kw or {}))
        except Exception as e:     # noqa: BLE001  a move that can't run here is skipped, never fatal
            print("  skip", a.name, name, type(e).__name__, e)
            return None
        if abs(a.x - a.home) > 12:            # a travelling move: walk back to the spot so nobody piles up
            t1 = a.walk(t1 + 0.05, a.home)
        if a.view != "front":
            t1 = a.turn("front", 1, t1 + 0.05)
        a.busy.append((t - 0.05, t1 + 0.1))
        return t1

    def travel_dx(self, a, name):
        """a walk/run/fly goes toward the side with more free room and stops short of the next character"""
        lo, hi = (580, 1340) if self.V else (230, 1690)
        others = [x for x in self.homes if abs(x - a.home) > 1]
        left = min([a.home - x - CLEAR for x in others if x < a.home] + [a.home - lo])
        right = min([x - a.home - CLEAR for x in others if x > a.home] + [hi - a.home])
        room = max(left, right, 1)
        d = min(DIST.get(name, 300), room)
        return -d if left > right else d

    def sing(self, a, a_line, b_line, extra=()):
        """lip sync: a mouth shape per sung word, closed to a smile in the gaps"""
        ws = sorted([w for ln in self.T[a_line:b_line + 1] for w in ln["words"]] + list(extra), key=lambda w: w["s"])
        for k, w in enumerate(ws):
            tok = (mv.tokens(w["w"]) or ["a"])[0]
            shape = "o" if re.search(r"[ou]", tok) and len(tok) <= 4 else ("wide" if len(tok) >= 5 or "a" in tok else "open")
            if a.name == "biscuit":
                shape = "open"
            a.mouth(shape, w["s"])
            nxt = ws[k + 1]["s"] if k + 1 < len(ws) else w["e"] + 1
            if nxt - w["e"] > 0.14:
                a.mouth("smile", w["e"])
            elif w["e"] - w["s"] > 0.3:
                a.mouth("open" if shape != "open" else "smile", w["s"] + (w["e"] - w["s"]) * 0.6)

    def groove(self, a, t0, t1):
        """when free: a small bounce on the beat (kids bounce more), Biscuit wags; blinks now and then"""
        gaps, cur = [], t0
        for s, e in sorted(a.busy):
            if e <= t0 or s >= t1:
                continue
            if s - cur > self.beat * 1.5:
                gaps.append((cur, s - 0.05))
            cur = max(cur, e)
        if t1 - cur > self.beat * 1.5:
            gaps.append((cur, t1))
        b = self.beat
        amp = (7 if a.name in KIDS else 4) * (1.6 if self.fast else 1)
        for g0, g1 in gaps:
            n = int((g1 - g0) / b)
            for i in range(n - 1):
                tt = g0 + i * b
                a.all({"y": -amp, "rotation": 2.2 if i % 4 < 2 else -2.2}, tt, b * 0.5, "sine.out")
                a.all({"y": 0}, tt + b * 0.5, b * 0.5, "sine.in")
            a.all({"y": 0, "rotation": 0}, g0 + max(0, n - 1) * b, min(0.3, b), "sine.inOut")
            if a.name == "biscuit" and g1 - g0 > 1.2:
                a.wag(g0 + 0.1, min(g1, g0 + 2.4))
            t = g0 + self.rnd.uniform(0.6, 2.0)
            while t < g1 - 0.3:
                a.blink(t)
                t += self.rnd.uniform(2.2, 4.0)

    # ------------------------------------------------------------------ shots
    def build_shots(self):
        spec, T, sb, st = self.spec, self.T, self.sb, self.st
        shots = spec["shots"]
        self.fast = spec.get("pace") == "fast"
        if self.fast:
            shots = split_fast(shots)
        if self.short:
            shots = [s for s in shots if s["lines"][0] <= self.short_end]
        cuts = [0.0] + [self.cut(s["lines"][0]) for s in shots[1:]] + [self.D]
        self.shot_objs = []
        for k, s in enumerate(shots):
            t0, t1 = cuts[k], cuts[k + 1]
            a_line, b_line = s["lines"]
            b_line = min(b_line, len(T) - 1)
            if k == len(shots) - 1 and not self.short:
                b_line = len(T) - 1           # the last shot also covers the encore lines
            if self.short:
                b_line = min(b_line, self.short_end)
            theme, tod, wea, arr = s["bg"]
            back, front, anim = bgkit.build(theme, tod, wea, arr, f"s{k}_", seed=spec.get("seed", 7) + k)
            trans = s.get("trans", ("iris", "wipe", "slide", "zoom", "bars", "swirl")[k % 6])
            if self.fast and "trans" not in s:
                trans = ("zoom", "whip", "iris", "swirl", "whip", "bars")[k % 6]
            sh = sb.shot(t0, t1, back, front, focus=960, trans=trans)
            anim(st, max(0.0, t0 - 0.7), t1)
            xs = place(s["cast"])
            order = sorted(xs, key=lambda n: (n in KIDS, n == "biscuit"))
            A = {}
            k_size = s.get("size", {1: 1.3, 2: 1.22, 3: 1.12}.get(len(xs), 1.0))
            self.homes = list(xs.values())
            for zi, n in enumerate(order):
                A[n] = self.actor(sh, n, xs[n], 20 + zi, k_size)
            sing = s.get("sing", "all")
            s["_sing"] = list(A) if sing == "all" else [n for n in as_list(sing, s, A) if n in A]
            # 1. cues from the song
            for cue in s.get("cues", []):
                kind, key, who, move = cue[:4]
                kw = cue[4] if len(cue) > 4 else None
                names = [n for n in as_list(who, s, A) if n in A]
                if kind == "word":
                    keys = (key,) if isinstance(key, str) else tuple(key)
                    for tok, ws, we in self.toks(a_line, b_line):
                        if tok in keys:
                            for j, n in enumerate(names):
                                self.do(A[n], move, max(t0 + 0.05, ws - 0.18 + j * 0.06), kw)
                elif kind == "line":
                    if a_line <= key <= b_line:
                        for j, n in enumerate(names):
                            self.do(A[n], move, max(t0 + 0.05, T[key]["start"] - 0.15 + j * 0.05), kw)
                elif kind == "at":
                    for j, n in enumerate(names):
                        self.do(A[n], move, t0 + key + j * 0.05, kw)
            # 2. chorus dance on the beat, one step per line, everyone together
            if s.get("dance"):
                steps = s.get("steps") or self.rnd.sample(FAST_STEPS if self.fast else DANCE_STEPS, 4)
                cue_busy = {n: list(a.busy) for n, a in A.items()}
                for i, li in enumerate(range(a_line, b_line + 1)):
                    ls = T[li]["start"] - 0.05
                    le = (T[li + 1]["start"] if li + 1 < len(T) else T[li]["end"] + 1.0) - 0.08
                    if li == b_line:
                        le = min(t1, le + 0.6)
                    n_b = max(2, int((le - ls) / self.beat))
                    for n, a in A.items():
                        if all(ls + n_b * self.beat <= s0 or ls >= e0 for s0, e0 in cue_busy[n]):
                            self.do(a, steps[i % len(steps)], ls, {"beat": self.beat, "n": n_b}, force=True)
            # 3. singers gesture on lines with nothing else going on
            for li in range(a_line, b_line + 1):
                for n in s["_sing"]:
                    a = A[n]
                    ls = T[li]["start"] - 0.1
                    if self.free(a, ls, ls + 1.6) and self.rnd.random() < (1.0 if self.fast and "_split" in s else s.get("auto", 0.7)):
                        pool = AUTO_DOG if n == "biscuit" else AUTO_HUMAN
                        self.do(a, self.rnd.choice(pool), ls)
            # 4. lip sync, grooving, blinking
            fill = [w for f in self.fill if t0 <= f["start"] < t1 for w in f["words"]]
            for n in s["_sing"]:
                self.sing(A[n], a_line, b_line, fill)
            for a in A.values():
                self.groove(a, t0 + 0.05, t1)
            # 5. pop words + sound effects
            for tok, ws, we in self.toks(a_line, b_line):
                if tok in spec.get("pop", {}):
                    self.popword(spec["pop"][tok], ws, self.hl.get(tok, RAIN[len(self.pops) % 6]))
                if tok in spec.get("sfx", {}):
                    self.sfx_ev.append((spec["sfx"][tok], ws + 0.05, 0.8))
            # 6. camera: slow push in; in the Short the camera follows whoever acts
            if self.fast:
                for i, li in enumerate(range(a_line, b_line + 1)):
                    ls = max(t0 + 0.02, T[li]["start"] - 0.06)
                    if ls < t1 - 0.4:
                        sb.cam(sh, ls, 1.0 + (0.075 if i % 2 == 0 else 0.025), 0, -12 if i % 2 == 0 else -4, 0.28, "power3.out")
            elif s.get("cam", "push") == "push" and t1 - t0 > 3:
                sb.cam(sh, t0 + 0.3, 1.0 + (0.05 if not s.get("dance") else 0.03), 0, -10, t1 - t0 - 0.3, "sine.inOut")
            if self.V:
                self.follow(sh, s, A, t0, t1, a_line, b_line)
            self.shot_objs.append((sh, s, A))

    def follow(self, sh, s, A, t0, t1, a_line, b_line):
        """vertical Short: pan to the singer(s); on group lines sweep across"""
        sing = s["_sing"]
        xs = sorted(A[n].x for n in sing) if sing else [960]
        self.sb.focus(sh, max(0.0, t0 - 0.6), sum(xs) / len(xs), 0.01)
        if len(xs) > 2:
            span = (min(xs) + 60, max(xs) - 60)
            t, i = t0 + 0.4, 0
            step = 1.6 if self.fast else 2.6
            while t < t1 - 1.0:
                self.sb.focus(sh, t, span[i % 2], step - 0.4)
                t += step
                i += 1

    # ------------------------------------------------------------------ ui + output
    def ui(self):
        sb, st, T, D, V = self.sb, self.st, self.T, self.D, self.V
        W, H = (1080, 1920) if V else (1920, 1080)
        letters, j = "", 0
        for ch in self.spec["title"]:
            if ch == " ":
                letters += "<span>&nbsp;</span>"
            else:
                letters += f'<span style="-webkit-text-stroke-color:{RAIN[j % 6]}">{ch}</span>'
                j += 1
        sb.ui_html(f'<div class="abs" id="title"><div>{letters}</div></div>')
        st.set("#title span", {"y": -420, "opacity": 0}, 0)
        st.tw("#title span", {"y": 0, "opacity": 1, "duration": 0.75, "ease": "bounce.out", "stagger": 0.05}, 0.2)
        st.tw("#title", {"scale": 0.2, "opacity": 0, "duration": 0.4, "ease": "back.in(1.6)"}, max(2.6, T[0]["start"] - 0.4))
        st.set("#fade", {"opacity": 1}, 0)
        st.tw("#fade", {"opacity": 0, "duration": 0.5}, 0.05)
        end_card = D - 2.6 if self.short else min(D - 3.0, T[-1]["end"] + 0.8)
        sb.ui_html('<div class="abs" id="bye">' + ("Watch the<br>full song!" if self.short else "Bye bye, friends!") + "</div>")
        st.set("#bye", {"scale": 0, "opacity": 1}, 0)
        st.tw("#bye", {"scale": 1, "duration": 0.6, "ease": "back.out(2)"}, end_card)
        for i in range(44):
            sb.ui_html(f'<div class="abs confetti" id="cf{i}" style="background:{RAIN[i % 6]};left:{self.rnd.randint(40, W - 40)}px"></div>')
            st.tw(f"#cf{i}", {"y": H + 170, "rotation": self.rnd.randint(200, 720), "x": self.rnd.randint(-120, 120),
                              "duration": self.rnd.uniform(2.4, 3.6), "ease": "none"}, end_card - 0.1 + self.rnd.uniform(0, 1.2))
        st.tw("#fade", {"opacity": 1, "duration": 0.6 if self.short else 0.9}, D - (0.6 if self.short else 1.0))
        if self.short:
            st.tw(".cap", {"opacity": 0, "duration": 0.2}, end_card - 0.2)
        T = sorted(T + self.fill, key=lambda ln: ln["start"])
        for i, ln in enumerate(T):
            if ln["start"] > end_card - 0.4:
                break
            if not ln.get("cap", True):
                continue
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
                st.tw(f"#w{i}_{jj}", {"color": self.hl.get(tk[0], "#ff6a00"), "scale": 1.12, "duration": 0.08}, ws_)
                st.tw(f"#w{i}_{jj}", {"scale": 1, "duration": 0.2}, ws_ + 0.1)
                k += len(tk)
        for p in self.pops:
            sb.ui_html(p)

    def css(self):
        if not self.V:
            c = """
#title{left:0;top:230px;width:1920px;text-align:center;z-index:80;font-family:Rounded,sans-serif;font-size:170px;font-weight:700;color:#fff;
 -webkit-text-stroke:13px #ff6a00;paint-order:stroke fill;text-shadow:0 14px 0 rgba(0,0,0,.15)}
.cap{left:0;width:1920px;bottom:34px;text-align:center;z-index:90}
.pill{display:inline-block;background:rgba(255,255,255,.93);border-radius:60px;padding:14px 46px;box-shadow:0 8px 0 rgba(0,0,0,.12);
 font-family:Rounded,sans-serif;font-size:66px;font-weight:700;color:#3a2a6a}
#bye{left:0;top:330px;width:1920px;text-align:center;z-index:95;font-family:Rounded,sans-serif;font-size:150px;font-weight:700;color:#fff;
 -webkit-text-stroke:12px #ff5a8a;paint-order:stroke fill}
"""
        else:
            c = """
#title{left:0;top:600px;width:1080px;text-align:center;z-index:80;font-family:Rounded,sans-serif;font-size:130px;font-weight:700;color:#fff;
 -webkit-text-stroke:12px #ff6a00;paint-order:stroke fill;text-shadow:0 12px 0 rgba(0,0,0,.15);line-height:1.1}
.cap{left:40px;width:1000px;top:250px;text-align:center;z-index:90}
.pill{display:inline-block;background:rgba(255,255,255,.94);border-radius:50px;padding:16px 38px;box-shadow:0 8px 0 rgba(0,0,0,.12);
 font-family:Rounded,sans-serif;font-size:74px;font-weight:700;color:#3a2a6a;line-height:1.15}
#bye{left:0;top:330px;width:1080px;text-align:center;z-index:95;font-family:Rounded,sans-serif;font-size:140px;font-weight:700;color:#fff;
 -webkit-text-stroke:12px #ff5a8a;paint-order:stroke fill;line-height:1.05}
"""
        return c + """
#title span{display:inline-block}
.pop{z-index:85;font-family:Rounded,sans-serif;font-size:96px;font-weight:700;-webkit-text-stroke:9px #fff;paint-order:stroke fill;
 text-shadow:0 8px 0 rgba(0,0,0,.18);opacity:0;transform:translate(-50%,-50%);white-space:nowrap}
.w{display:inline-block}
.dot{border-radius:50%;z-index:46;opacity:0}
.confetti{top:-60px;width:22px;height:30px;border-radius:5px;z-index:92}
.actor svg{width:100%;height:100%;overflow:visible}.actor .flip{transform-origin:50% 100%}
"""

    def write(self):
        self.build_shots()
        self.ui()
        os.makedirs(self.out, exist_ok=True)
        F = self.spec["folder"]
        src = self.song
        if self.short:
            src = os.path.join(F, "short_trim.wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", self.song, "-t", f"{self.D:.2f}", "-af",
                            f"afade=t=out:st={self.D - 1.6:.2f}:d=1.6", src], check=True)
        mixed = os.path.join(F, "song_sfx_short.wav" if self.short else "song_sfx.wav")
        sfx.mix(src, [e for e in self.sfx_ev if e[1] < self.D - 0.3], mixed)
        loudnorm(mixed)
        n = self.sb.write(self.out, self.spec["title"], mixed, self.css(), FONT)
        print(f"built {self.D:.1f} s ({'short' if self.short else 'main'}), {len(self.sb.shots)} shots, beat {self.beat:.3f}, tweens {n}, sfx {len(self.sfx_ev)}", flush=True)
        return self.out


# ---------------------------------------------------------------------- thumbnail
def thumbnail(spec, dst):
    """1280x720: the thumb background, the cast big and happy mid-move, the title on top"""
    th = spec["thumb"]
    from rig2d import Stage
    out = spec["out"] + "_thumb"
    st = Stage(2.0, unit_px=430, ground_y=1010)
    back, front, anim = bgkit.build(*th["bg"], "th_", seed=spec.get("seed", 7))
    st.html.append(f'<div class="abs" style="inset:0">{back}</div>')
    xs = place(th["cast"])
    for zi, n in enumerate(sorted(xs, key=lambda n: (n in KIDS, n == "biscuit"))):
        modname, h = CHARS[n]
        a = Actor(st, f"t{n}", importlib.import_module(modname), x=xs[n], ground=1040, height=h * 1.18, z=20 + zi)
        a.name, a.busy = n, []
        st.html.append(a.html())
        mv_ = th.get("moves", {}).get(n)
        if mv_:
            try:
                MOVES[mv_](a, 0.05, **({"dx": 0} if mv_ in TRAVEL else {}))   # stay on the spot, no pile-up
            except Exception as e:        # noqa: BLE001
                print("thumb move skipped", n, mv_, e)
        a.mouth("wide" if n != "biscuit" else "open", 0.0)
    st.html.append(f'<div class="abs" style="inset:0;z-index:60">{front}</div>')
    text = th.get("text", spec["title"])
    letters, j = "", 0
    for ch in text:
        if ch == " ":
            letters += "&nbsp;"
        else:
            letters += f'<span style="-webkit-text-stroke-color:{RAIN[j % 6]}">{ch}</span>'
            j += 1
    size = 200 if len(text) <= 12 else (165 if len(text) <= 17 else 135)
    st.ui.append(f'<div class="abs" style="left:0;top:36px;width:1920px;text-align:center;z-index:80;font-family:Rounded,sans-serif;font-size:{size}px;'
                 f'font-weight:700;color:#fff;-webkit-text-stroke:18px #ff5a1f;paint-order:stroke fill;text-shadow:0 16px 0 rgba(0,0,0,.22);transform:rotate(-2deg)">{letters}</div>')
    css = ".actor svg{width:100%;height:100%;overflow:visible}.actor .flip{transform-origin:50% 100%}"
    st.write(out, "thumb", extra_css=css, fonts_from=FONT)
    sh(f"{HF} snapshot --at {th.get('t', 0.9)} --no-end -o snap --timeout 120000", out)
    snaps = sorted(f for f in os.listdir(os.path.join(out, "snap")) if f.endswith(".png"))
    from PIL import Image
    Image.open(os.path.join(out, "snap", snaps[0])).convert("RGB").resize((1280, 720), Image.LANCZOS).save(dst, quality=92)
    return dst


def get_spec(name):
    """"module" (its SPEC) or "module:key" (its SPECS[key])"""
    if ":" in name:
        m, k = name.split(":", 1)
        return importlib.import_module(m).SPECS[k]
    return importlib.import_module(name).SPEC


def sh(cmd, cwd):
    print(">", cmd, flush=True)
    return subprocess.run(cmd, cwd=cwd, shell=True).returncode


def post_sheet(spec, folder_name):
    import posting_sheet as ps
    p = spec["post"]
    key = "_s4"
    ps.META[key] = dict(folder=os.path.basename(spec["folder"]), post=folder_name, name=spec["title"], **p)
    ps.main(key)


def make(modname, folder_name):
    spec = get_spec(modname)
    out = spec["out"]
    if os.path.isdir(os.path.join(out, "beats")):
        shutil.rmtree(os.path.join(out, "beats"))
    Video(spec).write()
    sh(f"{HF} beats > beats.log 2>&1", out)
    Video(spec).write()
    dst = os.path.join(ROOT, "youtube posting", folder_name)
    os.makedirs(dst, exist_ok=True)
    title = folder_name.split(". ", 1)[1]
    rc = sh(f'{HF} render -o "{os.path.join(dst, title + ".mp4")}" > render.log 2>&1', out)
    Video(spec, "v", short=True).write()
    rc2 = sh(f'{HF} render -o "{os.path.join(dst, title + " - Short.mp4")}" > render.log 2>&1', out + "_short")
    thumbnail(spec, os.path.join(dst, "thumbnail.jpg"))
    post_sheet(spec, folder_name)
    print("DONE", dst, rc, rc2, flush=True)
    return rc == 0 and rc2 == 0


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build":
        spec = get_spec(sys.argv[2])
        lay = sys.argv[3] if len(sys.argv) > 3 else "h"
        Video(spec, lay, short=lay == "v").write()
    elif cmd == "thumb":
        spec = get_spec(sys.argv[2])
        print(thumbnail(spec, sys.argv[3]))
    elif cmd == "short":                     # re-render only the Short: short <mod> "<N>. <Title>"
        spec = get_spec(sys.argv[2])
        dst = os.path.join(ROOT, "youtube posting", sys.argv[3])
        Video(spec, "v", short=True).write()
        sh(f'{HF} render -o "{os.path.join(dst, sys.argv[3].split(". ", 1)[1] + " - Short.mp4")}" > render.log 2>&1', spec["out"] + "_short")
        post_sheet(spec, sys.argv[3])
    elif cmd == "make":
        make(sys.argv[2], sys.argv[3])
