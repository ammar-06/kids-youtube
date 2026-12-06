"""Moosicland channel intro (5 s, 1920x1080): a buzzing bee loops in, hops across the name tapping each letter
up as the kids shout it, circles the cow and boops its nose, then flies into the camera as everything zooms away.

    python branding/intro.py [jingle.wav [start_s]]   -> branding/out/intro.mp4 (+ intro.wav)

Without a jingle the intro has only sound effects (for previewing the motion).

The kids' shout (branding/voice/kids_shout.wav, git-ignored), about 2 s for the whole name:
    edge-tts --voice en-US-AnaNeural --rate=-20% --pitch=+24Hz --text "Mooooo, zick, laaaand!" --write-media d20.mp3
silence trimmed, then a gang of kids: the voice + 3 copies pitched x1.08, x0.95, x1.16 (3-10 ms apart, quieter), presence EQ,
soft clip, hard compression, loudnorm -7 LUFS. Syllable onsets (SYL) measured from its loudness: Moo 0.00, zick 0.60, land 1.34.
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
D = 5.0
NAME = "Moosicland"
OUT = build.OUT
WORK = os.path.join(build.WORK, "intro")
BEAT = 0.43                         # 140 bpm, the jingle's tempo
SHOUT_T = 1.1                      # the kids start shouting the name (after the bee's entrance)
SYL = ((0.0, 3), (0.6, 3), (1.34, 4))   # (onset in kids_shout.wav, letters): Moo | sic | land
SHOUT_LEN = 1.97
WAVE_T = SHOUT_T + SHOUT_LEN + 0.05

LETTER_X = (548, 678, 784, 880, 948, 1020, 1098, 1180, 1288, 1395)   # centres of "Moosicland" (Fredoka 700, 190 px)
TAP_Y = 712                                                           # bee centre when it taps a letter (row centre y 865)
TILT = -0.0524                                                        # the name is rotated -3deg about x=960
FPS = 30


def bee_svg():
    """a chubby honey bee, facing right; viewBox 240x200, wings flap (#bwa, #bwb)"""
    return f"""<svg viewBox="-20 -40 240 200" width="240" height="200" style="overflow:visible">
<defs><clipPath id="bclip"><ellipse cx="100" cy="100" rx="72" ry="58"/></clipPath></defs>
<g id="bwa"><ellipse cx="82" cy="20" rx="30" ry="44" transform="rotate(-24 82 20)" fill="#e4f6ff" fill-opacity=".9" stroke="#6fa9c9" stroke-width="5"/></g>
<path d="M32 92 L2 100 L32 110 Z" fill="{build.INK}" stroke="{build.INK}" stroke-width="5" stroke-linejoin="round"/>
<ellipse cx="100" cy="100" rx="72" ry="58" fill="#ffd23f"/>
<g clip-path="url(#bclip)"><rect x="40" y="30" width="20" height="140" fill="#4a3426"/><rect x="78" y="30" width="20" height="140" fill="#4a3426"/></g>
<ellipse cx="100" cy="100" rx="72" ry="58" fill="none" stroke="{build.INK}" stroke-width="6"/>
<ellipse cx="88" cy="70" rx="26" ry="10" fill="#fff" opacity=".55"/>
<path d="M140 50 C 138 30, 146 14, 154 6" fill="none" stroke="{build.INK}" stroke-width="5" stroke-linecap="round"/>
<path d="M160 54 C 166 36, 178 24, 190 18" fill="none" stroke="{build.INK}" stroke-width="5" stroke-linecap="round"/>
<circle cx="155" cy="4" r="9" fill="#ff5a8a" stroke="{build.INK}" stroke-width="4"/><circle cx="192" cy="16" r="9" fill="#ff5a8a" stroke="{build.INK}" stroke-width="4"/>
<ellipse cx="136" cy="90" rx="11" ry="14" fill="#2b2230"/><ellipse cx="162" cy="90" rx="11" ry="14" fill="#2b2230"/>
<circle cx="140" cy="84" r="4.5" fill="#fff"/><circle cx="166" cy="84" r="4.5" fill="#fff"/>
<ellipse cx="124" cy="114" rx="10" ry="6" fill="#ff8fa8" opacity=".75"/><ellipse cx="166" cy="112" rx="8" ry="6" fill="#ff8fa8" opacity=".75"/>
<path d="M136 112 Q 150 130 160 110" fill="#8a2240" stroke="{build.INK}" stroke-width="4" stroke-linejoin="round"/>
<g id="bwb"><ellipse cx="112" cy="16" rx="26" ry="40" transform="rotate(18 112 16)" fill="#e4f6ff" fill-opacity=".9" stroke="#6fa9c9" stroke-width="5"/></g>
</svg>"""


def heart(x, y, size):
    return (f'<svg viewBox="0 0 100 92" width="{size}" height="{size * .92:.0f}" style="position:absolute;left:{x - size / 2}px;top:{y - size / 2}px;overflow:visible">'
            f'<path d="M50 88 C 18 64, 2 44, 6 24 C 10 4, 38 0, 50 22 C 62 0, 90 4, 94 24 C 98 44, 82 64, 50 88Z" fill="#ff5a8a" stroke="{build.INK}" stroke-width="6" stroke-linejoin="round"/>'
            f'<ellipse cx="28" cy="26" rx="10" ry="6" fill="#fff" opacity=".6" transform="rotate(-30 28 26)"/></svg>')


def letter_times():
    out = []
    for onset, k in SYL:                               # each syllable's letters pop in as the kids shout it
        for j in range(k):
            out.append(SHOUT_T + onset + j * 0.08)
    return out


def _spline(keys, t):
    """Catmull-Rom through (t, x, y) keys"""
    for i in range(len(keys) - 1):
        if keys[i][0] <= t <= keys[i + 1][0]:
            break
    p0, p1, p2, p3 = keys[max(i - 1, 0)], keys[i], keys[i + 1], keys[min(i + 2, len(keys) - 1)]
    u = (t - p1[0]) / max(p2[0] - p1[0], 1e-6)
    def c(a, b, cc, d):
        return 0.5 * (2 * b + (-a + cc) * u + (2 * a - 5 * b + 4 * cc - d) * u * u + (-a + 3 * b - 3 * cc + d) * u ** 3)
    return c(p0[1], p1[1], p2[1], p3[1]), c(p0[2], p1[2], p2[2], p3[2])


def boop_t():
    return letter_times()[-1] + 1.55


def bee_pos(t):
    """where the bee is at time t: loop in, hop the letters, circle the cow, boop, back off"""
    lt = letter_times()
    taps = [(tt, LETTER_X[i], TAP_Y + (LETTER_X[i] - 960) * TILT) for i, tt in enumerate(lt)]
    if t <= lt[0]:
        keys = [(-0.25, -260, 470), (0.0, -150, 420), (0.3, 330, 190), (0.5, 560, 330), (0.68, 470, 530),
                (0.84, 290, 440), (0.97, 360, 600), taps[0], taps[1]]
        return _spline(keys, t)
    if t <= lt[-1]:
        for (t0, x0, y0), (t1, x1, y1) in zip(taps, taps[1:]):
            if t0 <= t <= t1:
                u = (t - t0) / (t1 - t0)
                h = min(170, 30 + 330 * (t1 - t0))
                return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - h * np.sin(np.pi * u)
    td, tb = lt[-1], boop_t()
    keys = [taps[-2], taps[-1], (td + 0.25, 1530, 620), (td + 0.5, 1470, 300), (td + 0.75, 1190, 70), (td + 1.0, 760, 80),
            (td + 1.2, 560, 330), (td + 1.38, 690, 470), (tb, 830, 420), (tb + 0.18, 720, 350), (tb + 0.4, 760, 370)]
    if t <= tb + 0.18:
        return _spline(keys, t)
    return _spline(keys, min(t, tb + 0.4))


def bee_track():
    """bee position, sampled FPS times a second, from 0 to D"""
    ts = np.arange(0, D + 1e-6, 1 / FPS)
    xy = np.array([bee_pos(t) for t in ts])
    return ts, xy


def fly_bee(st, ts, xy, dur):
    """tweens that fly #bee along the sampled track: facing, tilt with the climb, flapping wings"""
    face = 1
    for k in range(len(ts) - 1):
        vx, vy = (xy[k + 1] - xy[k]) * FPS
        if abs(vx) > 60 and (vx > 0) != (face > 0):
            face = 1 if vx > 0 else -1
            st.tw("#beef", {"scaleX": face, "duration": 0.08, "ease": "none"}, ts[k])
        rot = float(np.clip(vy * 0.018, -24, 24)) * face
        st.tw("#bee", {"x": round(float(xy[k + 1][0]), 1), "y": round(float(xy[k + 1][1]), 1), "rotation": round(rot, 1),
                       "duration": 1 / FPS, "ease": "none"}, ts[k])
    st.set("#bee", {"x": round(float(xy[0][0]), 1), "y": round(float(xy[0][1]), 1)}, 0)
    flap = int(dur / 0.05)
    st.tw("#bwa", {"rotation": -30, "svgOrigin": "100 62", "duration": 0.025, "repeat": flap, "yoyo": True, "ease": "none"}, 0)
    st.tw("#bwb", {"rotation": 30, "svgOrigin": "104 62", "duration": 0.025, "repeat": flap, "yoyo": True, "ease": "none"}, 0)


BEE_HTML = ('<div class="abs" id="bee" style="left:-120px;top:-100px;width:240px;height:200px;z-index:95">'
            '<div id="beef" style="width:240px;height:200px">' + "{svg}" + '</div></div>')


def scene():
    st = Stage(D, unit_px=430, ground_y=1010)
    ts, xy = bee_track()
    lt = letter_times()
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
    lt, tb = letter_times(), boop_t()
    trail = [k for k in range(0, len(ts), 2) if ts[k] < lt[0] - 0.05 or lt[-1] + 0.1 < ts[k] < tb - 0.05]
    for n, k in enumerate(trail):                           # dotted trail behind the bee
        st.html.append(f'<div class="abs" id="bd{n}" style="left:{xy[k][0] - 15:.0f}px;top:{xy[k][1] + 10:.0f}px;width:30px;height:30px;'
                       f'border-radius:50%;background:#fff;border:6px solid {build.RAIN[n % 6]};z-index:60;opacity:0"></div>')
    st.html.append(f'<div class="abs" id="iheart" style="left:0;top:0;width:1920px;height:1080px;z-index:85;opacity:0">{heart(1140, 150, 190)}</div>')
    st.html.append('</div>')
    st.html.append(BEE_HTML.replace("{svg}", bee_svg()))

    # motion
    st.tw("#irays", {"rotation": 40, "duration": D, "ease": "none"}, 0)
    st.set("#icow", {"scale": 0, "rotation": -20}, 0)
    st.tw("#icow", {"scale": 1, "rotation": 0, "duration": 0.55, "ease": "back.out(2.2)"}, 0.2)
    t = 1.2
    while t < D - 0.55:                                     # bob on the beat
        st.tw("#icow", {"y": -22, "rotation": 4, "duration": BEAT / 2, "ease": "sine.out"}, t)
        st.tw("#icow", {"y": 0, "rotation": -4, "duration": BEAT / 2, "ease": "sine.in"}, t + BEAT / 2)
        t += BEAT
    for i, t0 in enumerate(lt):                             # each letter pops up as the bee taps it
        st.set(f"#il{i}", {"scale": 0, "y": 90}, 0)
        st.tw(f"#il{i}", {"scale": 1, "y": 0, "duration": 0.36, "ease": "back.out(3)"}, t0)
        st.tw(f"#il{i}", {"y": -36, "duration": 0.15, "ease": "power2.out"}, WAVE_T + i * 0.04)   # a wave across the name
        st.tw(f"#il{i}", {"y": 0, "duration": 0.22, "ease": "bounce.out"}, WAVE_T + 0.15 + i * 0.04)
    for i in range(6):
        for k in range(2):
            t0 = 0.7 + i * 0.18 + k * 1.8
            st.set(f"#in{i}", {"opacity": 0, "y": 40, "scale": 0.6}, t0)
            st.tw(f"#in{i}", {"opacity": 1, "y": -30, "scale": 1, "duration": 0.45, "ease": "back.out(2)"}, t0)
            st.tw(f"#in{i}", {"opacity": 0, "y": -120, "duration": 0.6, "ease": "power1.in"}, t0 + 1.0)
    fly_bee(st, ts, xy, D)
    for n, k in enumerate(trail):
        st.tw(f"#bd{n}", {"opacity": 0.9, "duration": 0.05}, ts[k])
        st.tw(f"#bd{n}", {"opacity": 0, "scale": 0.3, "duration": 0.45, "ease": "power1.in"}, ts[k] + 0.15)
    # boop: the cow squishes, a heart pops out
    st.tw("#icow", {"scaleX": 1.1, "scaleY": 0.88, "duration": 0.08, "ease": "power2.out"}, tb)
    st.tw("#icow", {"scaleX": 1, "scaleY": 1, "duration": 0.45, "ease": "elastic.out(1.2, 0.4)"}, tb + 0.08)
    st.set("#iheart", {"scale": 0, "transformOrigin": "1140px 150px"}, 0)
    st.tw("#iheart", {"opacity": 1, "scale": 1, "y": -30, "duration": 0.3, "ease": "back.out(3)"}, tb + 0.05)
    # the bee flies into the camera as everything zooms away
    st.tw("#bee", {"x": 960, "y": 560, "scale": 6, "opacity": 0, "duration": 0.5, "ease": "power2.in", "overwrite": "auto"}, D - 0.55)
    st.tw("#iall", {"scale": 1.9, "opacity": 0, "duration": 0.5, "ease": "power2.in"}, D - 0.55)
    return st


SHOUT = os.path.join(HERE, "voice", "kids_shout.wav")   # a gang of kids shouting "Mooo-zick-land!" (see the docstring)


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


def buzz_track(n, ts, xy, quiet=(), dur=None):
    """a bee buzz that follows a sampled track: panned with x, pitched with speed; 'quiet' = (start, end) spans at 10 %"""
    dur = dur or n / sfx.SR
    t = np.arange(n) / sfx.SR
    x = np.interp(t, ts, xy[:, 0])
    sp = np.hypot(np.gradient(xy[:, 0]), np.gradient(xy[:, 1])) * FPS
    sp = np.interp(t, ts, sp)
    f = 200 + np.clip(sp, 0, 3000) * 0.045 + 8 * np.sin(2 * np.pi * 7 * t)
    ph = np.cumsum(f) / sfx.SR
    y = (2 * (ph % 1) - 1) + 0.5 * (2 * ((2 * ph) % 1) - 1)          # buzzy saw
    y = sfx._lp(y, 0.28) * (0.75 + 0.25 * np.sin(2 * np.pi * 31 * t))
    y /= np.abs(y).max() + 1e-9
    g = np.ones(n)
    for a, b in quiet:
        g[(t > a) & (t < b)] = 0.1
    g = np.convolve(g, np.ones(2000) / 2000, mode="same")              # soft steps
    g *= np.clip(t / 0.15, 0, 1) * np.clip((dur - 0.15 - t) / 0.4, 0, 1)
    g *= np.clip((x + 200) / 300, 0.15, 1) * np.clip((2120 - x) / 300, 0.15, 1)   # quieter while off-screen
    pan = np.clip(x / 1920, 0, 1) * np.pi / 2
    return np.stack([y * g * np.cos(pan), y * g * np.sin(pan)], 1).astype(np.float32) * 1.25


def buzz(n):
    """the intro bee's buzz; quiet under the kids' shout so the name stays clear"""
    ts, xy = bee_track()
    return buzz_track(n, ts, xy, [(SHOUT_T - 0.08, SHOUT_T + SHOUT_LEN)], D)


def audio(jingle, dst, jingle_from=0.0):
    n = int(D * sfx.SR)
    base = np.zeros((n, 2), np.float32)
    if jingle:
        y = load(jingle)[int(jingle_from * sfx.SR):][:n]
        fade = int(0.5 * sfx.SR)
        if len(y) >= fade:
            y[-fade:] *= np.linspace(1, 0, fade)[:, None]
        duck = np.ones(len(y), np.float32)             # music steps back while the kids shout the name
        a, b = int((SHOUT_T - 0.1) * sfx.SR), int((SHOUT_T + SHOUT_LEN) * sfx.SR)
        r = int(0.12 * sfx.SR)
        duck[a:b] = 0.18
        duck[a:a + r] = np.linspace(1, 0.18, r)[: len(duck[a:a + r])]
        duck[b:b + r] = np.linspace(0.18, 1, r)[: len(duck[b:b + r])]
        base[:len(y)] = y * duck[:, None] * 0.9
    base += buzz(n) * 0.28
    if os.path.exists(SHOUT):
        v = load(SHOUT)
        i = int(SHOUT_T * sfx.SR)
        j = min(n, i + len(v))
        base[i:j] += v[: j - i]
    raw = dst.replace(".wav", "_base.wav")
    peak = np.abs(base).max()
    if peak > 0.98:
        base *= 0.98 / peak
    wavfile.write(raw, sfx.SR, (base * 32767).astype(np.int16))
    tb = boop_t()                      # no letter pops: they would cover the kids shouting the name
    ev = [("boing", 0.2, 0.45), ("sparkle", WAVE_T, 0.7), ("boing", tb, 0.8), ("pop", tb + 0.06, 0.6), ("whoosh", D - 0.6, 0.8)]
    sfx.mix(raw, ev, dst, level=0.45)
    os.remove(raw)
    story4.loudnorm(dst, -10.0)        # a little louder than the videos (-12): the kids' shout should pop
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
