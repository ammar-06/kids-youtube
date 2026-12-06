"""Moosicland channel intro (about 4.5 s, 1920x1080): the cow bounces in, the name pops in letter by letter,
music notes float up, everything zooms away into the video.

    python branding/intro.py [jingle.wav [start_s]]   -> branding/out/intro.mp4 (+ intro.wav)

Without a jingle the intro has only sound effects (for previewing the motion).

The kids' shout (branding/voice/kids_shout.wav, git-ignored) was made with edge-tts in .venv-tts:
    edge-tts --voice en-US-AnaNeural    --rate=+5% --pitch=+18Hz --text "Mooo-zick-land!" --write-media w_en-US-Ana.mp3
    edge-tts --voice en-GB-MaisieNeural --rate=+5% --pitch=+18Hz --text "Mooo-zick-land!" --write-media w_en-GB-Maisie.mp3
then mixed (Maisie at 0.45, no delay, no echo: those smear "land"), compressed and loudnorm'd to -9 LUFS.
"""
import os, subprocess, sys

import numpy as np
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "cartoon"))
import build  # noqa: E402  (cow(), note(), RAIN, story4)
import sfx  # noqa: E402
from rig2d import Stage  # noqa: E402

story4 = build.story4
D = 4.6
NAME = "Moosicland"
OUT = build.OUT
WORK = os.path.join(build.WORK, "intro")
BEAT = 0.43                         # 140 bpm, the jingle's tempo
LETTER_T0, LETTER_DT = 0.75, 0.09


def scene():
    st = Stage(D, unit_px=430, ground_y=1010)
    st.html.append('<div class="abs" id="iall" style="inset:0;transform-origin:960px 540px">'
                   '<div class="abs" style="inset:0;background:radial-gradient(circle at 50% 42%, #fff6b8 0%, #ffd84d 34%, #ffb21f 66%, #ff8a00 100%)"></div>'
                   '<div class="abs" id="irays" style="left:960px;top:420px;width:0;height:0">'
                   + "".join(f'<div class="abs" style="left:0;top:-60px;width:1500px;height:120px;transform-origin:0 50%;transform:rotate({k * 24}deg);'
                             'background:linear-gradient(90deg, rgba(255,255,255,.42), rgba(255,255,255,0));clip-path:polygon(0 50%, 100% 0, 100% 100%)"></div>'
                             for k in range(15)) +
                   '</div>'
                   '<div class="abs" style="left:-100px;top:800px;width:2120px;height:420px;'
                   'background:radial-gradient(ellipse at 50% 0%, #7fd65a 0%, #4cb83a 60%, #3a9e2e 100%);border-radius:50% 50% 0 0 / 34% 34% 0 0"></div>')
    st.html.append(f'<div class="abs" id="icow" style="left:0;top:0;width:1920px;height:1080px;transform-origin:960px 365px">'
                   f'{build.cow(600, 960, 50, z=50)}</div>')
    notes = ((560, 230, 90, 0, -14, False), (1290, 200, 96, 5, 12, True), (500, 560, 80, 3, -8, True),
             (1360, 560, 84, 0, 10, False), (700, 110, 70, 2, 8, False), (1180, 520, 74, 4, -10, True))
    for i, (x, y, s, c, r, d) in enumerate(notes):
        st.html.append(f'<div class="abs" id="in{i}" style="left:0;top:0;width:1920px;height:1080px;opacity:0">'
                       f'{build.note(x, y, s, build.RAIN[c], r, d)}</div>')
    letters = "".join(f'<span id="il{i}" style="display:inline-block;-webkit-text-stroke-color:{build.RAIN[i % 6]}">{ch}</span>'
                      for i, ch in enumerate(NAME))
    st.html.append('<div class="abs" style="left:0;top:770px;width:1920px;text-align:center;z-index:80;font-family:Rounded,sans-serif;'
                   'font-size:190px;font-weight:700;line-height:1;color:#fff;-webkit-text-stroke:21px #ff5a1f;paint-order:stroke fill;'
                   f'text-shadow:0 15px 0 rgba(0,0,0,.22);transform:rotate(-3deg);white-space:nowrap">{letters}</div>')
    st.html.append('</div>')

    # motion
    st.tw("#irays", {"rotation": 40, "duration": D, "ease": "none"}, 0)
    st.set("#icow", {"scale": 0, "rotation": -20}, 0)
    st.tw("#icow", {"scale": 1, "rotation": 0, "duration": 0.55, "ease": "back.out(2.2)"}, 0.12)
    t = 1.2
    while t < 3.9:                                     # bob on the beat
        st.tw("#icow", {"y": -22, "rotation": 4, "duration": BEAT / 2, "ease": "sine.out"}, t)
        st.tw("#icow", {"y": 0, "rotation": -4, "duration": BEAT / 2, "ease": "sine.in"}, t + BEAT / 2)
        t += BEAT
    for i in range(len(NAME)):
        st.set(f"#il{i}", {"scale": 0, "y": 90}, 0)
        st.tw(f"#il{i}", {"scale": 1, "y": 0, "duration": 0.36, "ease": "back.out(3)"}, LETTER_T0 + i * LETTER_DT)
        st.tw(f"#il{i}", {"y": -36, "duration": 0.15, "ease": "power2.out"}, 2.25 + i * 0.05)   # a wave across the name
        st.tw(f"#il{i}", {"y": 0, "duration": 0.22, "ease": "bounce.out"}, 2.4 + i * 0.05)
    for i in range(6):
        for k in range(2):
            t0 = 0.5 + i * 0.22 + k * 1.7
            st.set(f"#in{i}", {"opacity": 0, "y": 40, "scale": 0.6}, t0)
            st.tw(f"#in{i}", {"opacity": 1, "y": -30, "scale": 1, "duration": 0.45, "ease": "back.out(2)"}, t0)
            st.tw(f"#in{i}", {"opacity": 0, "y": -120, "duration": 0.6, "ease": "power1.in"}, t0 + 1.0)
    st.tw("#iall", {"scale": 1.9, "opacity": 0, "duration": 0.5, "ease": "power2.in"}, D - 0.55)
    return st


SHOUT = os.path.join(HERE, "voice", "kids_shout.wav")   # two kid voices: "Mooo-zick-land!" (edge-tts Ana + Maisie)
SHOUT_T = 0.72                                          # lands while the letters pop in


def load(path, n=None):
    sr, y = wavfile.read(path)
    if y.dtype.kind == "i":
        y = y.astype(np.float32) / np.iinfo(y.dtype).max
    if y.ndim == 1:
        y = np.stack([y, y], 1)
    if sr != sfx.SR:
        idx = np.arange(0, len(y), sr / sfx.SR).astype(int)
        y = y[idx[idx < len(y)]]
    return y[:n].astype(np.float32) if n else y.astype(np.float32)


def audio(jingle, dst, jingle_from=0.0):
    n = int(D * sfx.SR)
    base = np.zeros((n, 2), np.float32)
    if jingle:
        y = load(jingle)[int(jingle_from * sfx.SR):][:n]
        fade = int(0.5 * sfx.SR)
        if len(y) >= fade:
            y[-fade:] *= np.linspace(1, 0, fade)[:, None]
        duck = np.ones(len(y), np.float32)             # music steps back while the kids shout the name
        a, b = int((SHOUT_T - 0.1) * sfx.SR), int((SHOUT_T + 1.1) * sfx.SR)
        r = int(0.12 * sfx.SR)
        duck[a:b] = 0.4
        duck[a:a + r] = np.linspace(1, 0.4, r)[: len(duck[a:a + r])]
        duck[b:b + r] = np.linspace(0.4, 1, r)[: len(duck[b:b + r])]
        base[:len(y)] = y * duck[:, None] * 0.9
    if os.path.exists(SHOUT):
        v = load(SHOUT)
        i = int(SHOUT_T * sfx.SR)
        j = min(n, i + len(v))
        base[i:j] += v[: j - i] * 1.25
    raw = dst.replace(".wav", "_base.wav")
    peak = np.abs(base).max()
    if peak > 0.98:
        base *= 0.98 / peak
    wavfile.write(raw, sfx.SR, (base * 32767).astype(np.int16))
    ev = [("boing", 0.12, 1.0)]        # no letter pops: they would cover the kids shouting the name
    ev += [("sparkle", 1.75, 0.9), ("whoosh", D - 0.6, 0.9)]
    sfx.mix(raw, ev, dst, level=0.45)
    os.remove(raw)
    story4.loudnorm(dst, -12.0)        # same level as the videos
    return dst


def main():
    jingle = sys.argv[1] if len(sys.argv) > 1 else None
    jingle_from = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    os.makedirs(OUT, exist_ok=True)
    wav = audio(jingle, os.path.join(OUT, "intro.wav"), jingle_from)
    st = scene()
    css = ".actor svg{width:100%;height:100%;overflow:visible}html,body,#root{background:#fff!important}"
    st.write(WORK, "intro", audio=wav, extra_css=css, fonts_from=story4.FONT)
    dst = os.path.join(OUT, "intro.mp4")
    rc = subprocess.run(f'{story4.HF} render -o "{dst}" > render.log 2>&1', cwd=WORK, shell=True).returncode
    print("intro", "OK" if rc == 0 and os.path.exists(dst) else f"FAILED rc={rc} (see {WORK}/render.log)", dst)


if __name__ == "__main__":
    main()
