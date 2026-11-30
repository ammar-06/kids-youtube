"""'Touch Your Nose!' (body parts action song) in the playroom.

    python cartoon/touch_your_nose.py [short]
Script:
  intro    everyone waves "Hello, friends!", hops on "Yes!", wiggles on "touch and wiggle"
  verse 1  Zara steps up: everyone touches their nose, tapping on each "nose"; Zara boops her nose on "beep, beep"
  chorus   head / tummy / hands (clap) / toes (bend) on their words, wiggle-giggle, touch + point, hops on one-two-three
  verse 2  Biscuit steps up: everyone touches both ears; Biscuit flaps his floppy ears on "wiggles", everyone cups ears to listen
  verse 3  Grandpa steps up: everyone pats their tummy on each "tummy"; Grandpa's belly bounces as he laughs
  verse 4  Mo steps up: everyone bends to their toes; Mo dips lower on each "down"
  verse 5  Mom and Dad step up: everyone pats their head, tapping on each "head" and "pat"
  outro    nose, ears, tummy, head, toes on their words, hop on "proud", clap, wave bye-bye
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import family_song as fs  # noqa: E402

ROOT = os.path.dirname(HERE)
HL = {"nose": "#ff3b3b", "ears": "#ff8a00", "tummy": "#2fb84a", "toes": "#1f8fff", "head": "#a259ff", "beep": "#ff3b3b", "pat": "#a259ff"}


def line_span(c, i):
    return c.T[i]["start"], c.T[i]["end"]


def touch_line(c, i, names, targets, tap_toks):
    s, e = line_span(c, i)
    taps = [t for _, t in c.wtimes(i, i, *tap_toks)]
    for n in names:
        c.touch(n, s - 0.3, max(0.3, e - s + 0.1), targets, taps)


def intro(c):
    st, T = c.st, c.T
    for n in c.humans:
        st.wave(n, T[0]["start"], 1.4, "r" if n != "grandpa" else "l")
    for _, t in c.wtimes(0, 0, "yes"):
        for n in c.people:
            st.hop(n, t - 0.1, 90, 0.5)
        c.popword("YES!", t, "#ff6a00", center=True)
    for _, t in c.wtimes(1, 1, "wiggle"):
        for n in c.people:
            st.wiggle(n, t - 0.1, t + 1.0, 0.25)


def v_nose(c, a):
    st, T = c.st, c.T
    c.feature([("zara", c.CX)], T[a]["start"], T[a + 3]["end"])
    st.sing("zara", c.words_of(a, a + 3))
    for i in (a, a + 2):
        touch_line(c, i, c.people, {"r": "nose"}, ("nose",))
        for _, t in c.wtimes(i, i, "nose"):
            c.popword("NOSE!", t, HL["nose"])
    touch_line(c, a + 1, ["zara"], {"l": "nose"}, ("nose",))
    for _, t in c.wtimes(a + 3, a + 3, "beep"):
        c.touch("zara", t - 0.28, 0.12, {"r": "nose"})
        c.popword("BEEP!", t, HL["beep"])
        st.tw("#c-zara svg", {"scaleY": 0.95, "transformOrigin": "50% 100%", "duration": 0.08, "yoyo": True, "repeat": 1}, t)


def v_ears(c, a):
    st, T = c.st, c.T
    c.feature([("biscuit", c.CX)], T[a]["start"], T[a + 3]["end"])
    st.sing("biscuit", c.words_of(a, a + 3))
    for i in (a, a + 2):
        touch_line(c, i, c.people, {"r": "ear_r", "l": "ear_l"}, ("ears",))
        for _, t in c.wtimes(i, i, "ears"):
            c.popword("EARS!", t, HL["ears"])
    s, e = line_span(c, a + 1)
    k, t = 0, s
    while t < e + 0.3:   # floppy ear flaps
        st.rot("biscuit", "ear-r", -28 if k % 2 == 0 else 6, t, c.beat / 2)
        st.rot("biscuit", "ear-l", 28 if k % 2 == 0 else -6, t, c.beat / 2)
        t += c.beat / 2
        k += 1
    st.rot("biscuit", "ear-r", 0, t, 0.2)
    st.rot("biscuit", "ear-l", 0, t, 0.2)
    for _, t in c.wtimes(a + 1, a + 1, "wiggles"):
        c.popword("WIGGLE!", t, "#ff8a00")
    s, e = line_span(c, a + 3)   # listen: cup ears and lean
    for n in c.people:
        c.touch(n, s - 0.3, e - s, {"r": "ear_r", "l": "ear_l"})
        st.rot(n, "head", 8 if c.slots[n] < c.CX else -8, s - 0.2, 0.3)
        st.rot(n, "head", 0, e + 0.1, 0.3)
    for _, t in c.wtimes(a + 3, a + 3, "listen"):
        c.popword("LISTEN!", t, "#1f8fff", center=True)


def v_tummy(c, a):
    st, T = c.st, c.T
    c.feature([("grandpa", c.CX)], T[a]["start"], T[a + 3]["end"])
    st.sing("grandpa", c.words_of(a, a + 3))
    for i in (a, a + 2):
        touch_line(c, i, c.people, {"r": "tummy", "l": "tummy"}, ("tummy",))
    for i in (a + 1, a + 3):
        touch_line(c, i, ["grandpa"], {"r": "tummy", "l": "tummy"}, ("pats", "tummy", "round", "happy"))
    for _, t in c.wtimes(a, a + 3, "tummy"):
        c.popword("TUMMY!", t, HL["tummy"])
        st.tw("#c-grandpa svg", {"scaleX": 1.06, "scaleY": 0.96, "transformOrigin": "50% 100%", "duration": 0.08}, t)
        st.tw("#c-grandpa svg", {"scaleX": 1, "scaleY": 1, "duration": 0.35, "ease": "elastic.out(1, 0.35)"}, t + 0.08)
    s, e = line_span(c, a + 3)
    st.mouth("grandpa", "wide", e - 0.1)
    st.mouth("grandpa", "smile", e + 0.7)
    for n in c.people:
        if n != "grandpa":
            st.mouth(n, "wide", e)
            st.mouth(n, "smile", e + 0.6)


def v_toes(c, a):
    st, T = c.st, c.T
    c.feature([("mo", c.CX)], T[a]["start"], T[a + 3]["end"])
    st.sing("mo", c.words_of(a, a + 3))
    for i in (a, a + 2):
        s, e = line_span(c, i)
        for n in c.people:
            c.bend(n, s - 0.15, max(0.3, e - s - 0.1))
        for _, t in c.wtimes(i, i, "toes"):
            c.popword("TOES!", t, HL["toes"])
    s, e = line_span(c, a + 1)
    c.bend("mo", s, e - s)
    for k, (_, t) in enumerate(c.wtimes(a + 3, a + 3, "down")):
        sel = "#c-mo svg"
        st.tw(sel, {"scaleY": 0.92 - 0.06 * k, "scaleX": 1.03 + 0.02 * k, "transformOrigin": "50% 100%", "duration": 0.15}, t - 0.05)
        c.popword("DOWN!", t, HL["toes"])
    s, e = line_span(c, a + 3)
    st.tw("#c-mo svg", {"scaleY": 1, "scaleX": 1, "duration": 0.4, "ease": "back.out(2.5)"}, e + 0.1)
    st.hop("mo", e + 0.2, 90, 0.5)


def v_head(c, a):
    st, T = c.st, c.T
    c.feature([("mom", c.CX - 120), ("dad", c.CX + 120)], T[a]["start"], T[a + 3]["end"])
    st.sing("mom", c.words_of(a, a + 3))
    st.sing("dad", c.words_of(a, a + 3))
    for i in (a, a + 2):
        touch_line(c, i, c.people, {"r": "head", "l": "head"}, ("head",))
    for i in (a + 1, a + 3):
        touch_line(c, i, ["mom", "dad"], {"r": "head", "l": "head"}, ("pat", "heads", "head"))
    for _, t in c.wtimes(a, a + 2, "head"):
        c.popword("HEAD!", t, HL["head"])
    for _, t in c.wtimes(a + 3, a + 3, "pat"):
        c.popword("PAT!", t, HL["pat"])


def chorus(c, a):
    st, T = c.st, c.T
    seq = c.wtimes(a, a, "head", "tummy", "hands", "toes")
    for k, (tok, t) in enumerate(seq):
        nxt = seq[k + 1][1] if k + 1 < len(seq) else t + 0.6
        hold = max(0.05, nxt - t - 0.55)
        for n in c.people:
            if tok == "head":
                c.touch(n, t - 0.25, hold, {"r": "head", "l": "head"})
            elif tok == "tummy":
                c.touch(n, t - 0.25, hold, {"r": "tummy", "l": "tummy"})
            elif tok == "hands":
                st.clap(n, t - 0.35, [t])
            elif tok == "toes":
                c.bend(n, t - 0.2, 0.35)
        c.popword(tok.upper() + "!", t, HL.get(tok, "#ff3b8a"))
    s, e = T[a + 1]["start"], T[a + 1]["end"]
    for n in c.people:
        st.wiggle(n, s - 0.1, e + 0.1, 0.25)
        st.mouth(n, "wide", s)
    for _, t in c.wtimes(a + 1, a + 1, "giggle"):
        c.popword("GIGGLE!", t, "#ff3b8a")
    for tok, t in c.wtimes(a + 2, a + 2, "touch", "point"):
        for n in c.people:
            if tok == "touch":
                c.touch(n, t - 0.25, 0.25, {"r": "nose"})
            elif n in c.humans:
                st.point(n, "r", t - 0.2, -150 if n in fs.KIDS else -115, 0.5)
    nums = {"one": "1", "two": "2", "three": "3"}
    for k, (tok, t) in enumerate(c.wtimes(a + 3, a + 3, "one", "two", "three")):
        for n in c.people:
            st.hop(n, t - 0.08, 60 + 20 * k, 0.42)
        c.popword(nums[tok], t, ["#ff5a5f", "#ffb400", "#3ec300"][k % 3])
    for _, t in c.wtimes(a + 3, a + 3, "me"):
        for n in c.humans:
            st.point(n, "r", t - 0.15, 200, 0.5)
            st.point(n, "l", t - 0.15, -20, 0.5)
    t0, t1 = T[a]["start"] - 0.2, T[a + 3]["end"] + 0.2
    st.camera(t0, 1.04 if c.layout == "h" else 1.0, 8 if c.layout == "h" else 0, 0, (t1 - t0) / 2, "sine.inOut")
    st.camera(t0 + (t1 - t0) / 2, 1.0, 0, 0, (t1 - t0) / 2, "sine.inOut")


def outro(c, a):
    st, T = c.st, c.T
    seq = c.wtimes(a, a + 1, "nose", "ears", "tummy", "head", "toes", "proud")
    for k, (tok, t) in enumerate(seq):
        for n in c.people:
            if tok == "nose":
                c.touch(n, t - 0.25, 0.15, {"r": "nose"})
            elif tok == "ears":
                c.touch(n, t - 0.25, 0.15, {"r": "ear_r", "l": "ear_l"})
            elif tok == "tummy":
                c.touch(n, t - 0.25, 0.15, {"r": "tummy", "l": "tummy"})
            elif tok == "head":
                c.touch(n, t - 0.25, 0.15, {"r": "head", "l": "head"})
            elif tok == "toes":
                c.bend(n, t - 0.2, 0.3)
            elif tok == "proud":
                st.hop(n, t, 110, 0.55)
        if tok != "proud":
            c.popword(tok.upper() + "!", t, HL[tok])
    for _, t in c.wtimes(a + 2, a + 2, "clap"):
        for n in c.people:
            st.clap(n, t - 0.35, [t, t + 0.4])


SPEC = dict(
    folder=os.path.join(ROOT, "videos", "2026-11-30 - Touch Your Nose"),
    out=os.path.join(ROOT, "cartoon3d", "touchnose"),
    title="Touch Your Nose!", theme="playroom", bpm=110, highlight=HL, seed=21,
    slots={"h": {"grandpa": 300, "mo": 520, "biscuit": 720, "mom": 1230, "zara": 1440, "dad": 1650}},
    intro=intro, verses=[v_nose, v_ears, v_tummy, v_toes, v_head], chorus=chorus, outro=outro,
)

if __name__ == "__main__":
    fs.cli(SPEC)
