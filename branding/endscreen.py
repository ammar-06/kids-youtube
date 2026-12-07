"""Moosicland end screen (10 s, 1920x1080), added after every main video by add_intro.py.

Kids shout "Subscribe!" and "Watch more songs!", the bee circles the subscribe ring, the cow sings along.
It leaves room for YouTube's end-screen elements (YouTube Studio > Editor > End screen):
    video 1:   x 130..890,  y 255..683  (16:9)          video 2:   x 1030..1790, y 255..683
    subscribe: the ring centred at (960, 870), 250 px across

    python branding/endscreen.py [jingle.wav]   -> branding/out/endscreen.mp4 (+ endscreen.wav)

"Made for kids" videos cannot have clickable end screens, so the videos use the 5 s version instead (no empty boxes:
the bee taps a big subscribe button while the kids shout "Subscribe!" twice):

    python branding/endscreen.py --short [jingle.wav]   -> branding/out/endscreen5.mp4 (+ endscreen5.wav)
"""
import os, subprocess, sys

import numpy as np
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import intro  # noqa: E402  (bee, buzz, load, Stage, build, sfx)
from intro import build, sfx, Stage, FPS  # noqa: E402

story4 = build.story4
D = 10.0
OUT = build.OUT
WORK = os.path.join(build.WORK, "endscreen")
JINGLE = os.path.join(os.path.dirname(HERE), "videos", "2026-12-06 - Moosicland Jingle", "song.wav")
VOICE = os.path.join(HERE, "voice")
SHOUTS = (("subscribe.wav", 0.5), ("watch_more.wav", 4.4))
SLOTS = ((130, 255), (1030, 255))
SLOT_W, SLOT_H = 760, 428
RING = (960, 870, 125)
TITLE = "Subscribe!"
BEAT = 0.43

D5 = 5.0
SHOUTS5 = (("subscribe.wav", 0.4), ("subscribe.wav", 2.2))
BTN = (960, 500, 680, 190)                          # centre x, centre y, width, height
TAP = 2.2


def bee_track():
    """in from the right over the title, down to the ring, then round and round it"""
    ts = np.arange(0, D + 1e-6, 1 / FPS)
    cx, cy, _ = RING
    t_orbit = 2.2
    keys = [(-0.3, 2250, 330), (0.0, 2100, 300), (0.7, 1500, 150), (1.3, 1150, 330), (1.8, 1250, 640),
            (t_orbit, cx + 215, cy)]
    out = []
    for t in ts:
        if t <= t_orbit:
            out.append(intro._spline(keys, t))
        else:
            a = (t - t_orbit) / 2.6 * 2 * np.pi                 # clockwise from the right-hand side
            out.append((cx + 215 * np.cos(a), cy + 120 * np.sin(a)))
    return ts, np.array(out)


def scene():
    st = Stage(D, unit_px=430, ground_y=1010)
    ts, xy = bee_track()
    cx, cy, r = RING
    st.html.append('<div class="abs" id="eall" style="inset:0;opacity:0">'
                   '<div class="abs" style="inset:0;background:radial-gradient(circle at 50% 45%, #fff6b8 0%, #ffd84d 34%, #ffb21f 66%, #ff8a00 100%)"></div>'
                   '<div class="abs" id="erays" style="left:960px;top:470px;width:0;height:0">'
                   + "".join(f'<div class="abs" style="left:0;top:-60px;width:1500px;height:120px;transform-origin:0 50%;transform:rotate({k * 24}deg);'
                             'background:linear-gradient(90deg, rgba(255,255,255,.36), rgba(255,255,255,0));clip-path:polygon(0 50%, 100% 0, 100% 100%)"></div>'
                             for k in range(15)) +
                   '</div>'
                   '<div class="abs" style="left:-100px;top:760px;width:2120px;height:420px;'
                   'background:radial-gradient(ellipse at 50% 0%, #7fd65a 0%, #4cb83a 60%, #3a9e2e 100%);border-radius:50% 50% 0 0 / 30% 30% 0 0"></div>')
    for i, (x, y) in enumerate(SLOTS):                   # where YouTube's "next video" boxes go
        st.html.append(f'<div class="abs" id="es{i}" style="left:{x}px;top:{y}px;width:{SLOT_W}px;height:{SLOT_H}px;box-sizing:border-box;'
                       'border:10px solid #fff;border-radius:30px;background:rgba(255,255,255,.3);box-shadow:0 12px 0 rgba(0,0,0,.13);z-index:40;'
                       f'transform-origin:{SLOT_W / 2}px {SLOT_H / 2}px">'
                       f'<svg viewBox="0 0 100 100" width="130" height="130" style="position:absolute;left:{SLOT_W / 2 - 75}px;top:{SLOT_H / 2 - 75}px">'
                       '<circle cx="50" cy="50" r="46" fill="rgba(255,255,255,.75)"/><path d="M40 30 L72 50 L40 70 Z" fill="#ff5a1f"/></svg></div>')
    st.html.append(f'<div class="abs" id="ering" style="left:{cx - r}px;top:{cy - r}px;width:{2 * r}px;height:{2 * r}px;border-radius:50%;'
                   'box-sizing:border-box;border:12px solid #fff;background:rgba(255,255,255,.25);'
                   'box-shadow:0 0 0 10px rgba(255,90,31,.55), 0 10px 0 10px rgba(0,0,0,.1);z-index:45"></div>')
    st.html.append(f'<div class="abs" id="ecow" style="left:0;top:0;width:1920px;height:1080px;transform-origin:330px 930px">'
                   f'{build.cow(290, 330, 735, z=50)}</div>')
    notes = ((120, 720, 70, 0, -14, False), (520, 690, 76, 5, 12, True), (90, 930, 60, 3, -8, True), (585, 900, 64, 4, 10, False))
    for i, (x, y, s, c, rr, d) in enumerate(notes):
        st.html.append(f'<div class="abs" id="en{i}" style="left:0;top:0;width:1920px;height:1080px;opacity:0">'
                       f'{build.note(x, y, s, build.RAIN[c], rr, d)}</div>')
    st.html.append(f'<div class="abs" id="eword" style="left:0;top:0;width:1920px;height:1080px">'
                   f'{build.wordmark("Moosicland", 118, 1150, 850, 760, rot=-3)}</div>')
    letters = "".join(f'<span id="et{i}" style="display:inline-block;-webkit-text-stroke-color:{build.RAIN[i % 6]}">{ch}</span>'
                      for i, ch in enumerate(TITLE))
    st.html.append('<div class="abs" id="etitle" style="left:0;top:38px;width:1920px;text-align:center;z-index:80;font-family:Rounded,sans-serif;'
                   'font-size:170px;font-weight:700;line-height:1;color:#fff;-webkit-text-stroke:20px #ff5a1f;paint-order:stroke fill;'
                   f'text-shadow:0 14px 0 rgba(0,0,0,.2);transform:rotate(-2deg);white-space:nowrap;transform-origin:960px 100px">{letters}</div>')
    st.html.append('</div>')
    st.html.append(intro.BEE_HTML.replace("{svg}", intro.bee_svg()))

    # motion
    st.tw("#eall", {"opacity": 1, "duration": 0.4, "ease": "power1.out"}, 0)
    st.tw("#erays", {"rotation": 60, "duration": D, "ease": "none"}, 0)
    for i in range(2):
        st.set(f"#es{i}", {"scale": 0}, 0)
        st.tw(f"#es{i}", {"scale": 1, "duration": 0.5, "ease": "back.out(1.8)"}, 0.2 + i * 0.12)
        for t0 in (SHOUTS[1][1], SHOUTS[1][1] + 2.6):     # "watch more songs!": the boxes bounce
            st.tw(f"#es{i}", {"scale": 1.05, "duration": 0.15, "ease": "power2.out"}, t0 + i * 0.1)
            st.tw(f"#es{i}", {"scale": 1, "duration": 0.4, "ease": "elastic.out(1.2,0.5)"}, t0 + 0.15 + i * 0.1)
    st.set("#ering", {"scale": 0}, 0)
    st.tw("#ering", {"scale": 1, "duration": 0.5, "ease": "back.out(2)"}, 0.45)
    t = 1.2
    while t < D - 0.5:                                    # the ring pulses: tap here
        st.tw("#ering", {"scale": 1.08, "duration": 0.3, "ease": "sine.out"}, t)
        st.tw("#ering", {"scale": 1, "duration": 0.5, "ease": "sine.in"}, t + 0.3)
        t += 1.2
    st.set("#ecow", {"scale": 0, "rotation": -15}, 0)
    st.tw("#ecow", {"scale": 1, "rotation": 0, "duration": 0.5, "ease": "back.out(2.2)"}, 0.3)
    t = 1.0
    while t < D - 0.3:
        st.tw("#ecow", {"y": -16, "rotation": 4, "duration": BEAT / 2, "ease": "sine.out"}, t)
        st.tw("#ecow", {"y": 0, "rotation": -4, "duration": BEAT / 2, "ease": "sine.in"}, t + BEAT / 2)
        t += BEAT
    for i in range(len(notes)):
        for k in range(3):
            t0 = 0.8 + i * 0.25 + k * 3.0
            st.set(f"#en{i}", {"opacity": 0, "y": 30, "scale": 0.6}, t0)
            st.tw(f"#en{i}", {"opacity": 1, "y": -20, "scale": 1, "duration": 0.45, "ease": "back.out(2)"}, t0)
            st.tw(f"#en{i}", {"opacity": 0, "y": -100, "duration": 0.6, "ease": "power1.in"}, t0 + 1.3)
    st.set("#eword", {"scale": 0, "transformOrigin": "1530px 910px"}, 0)
    st.tw("#eword", {"scale": 1, "duration": 0.5, "ease": "back.out(2)"}, 0.6)
    for i in range(len(TITLE)):                           # the title pops in as the kids shout it
        st.set(f"#et{i}", {"scale": 0, "y": 60}, 0)
        st.tw(f"#et{i}", {"scale": 1, "y": 0, "duration": 0.35, "ease": "back.out(3)"}, SHOUTS[0][1] + i * 0.06)
    t = 2.0
    while t < D - 1:                                      # and waves now and then
        for i in range(len(TITLE)):
            st.tw(f"#et{i}", {"y": -26, "duration": 0.15, "ease": "power2.out"}, t + i * 0.04)
            st.tw(f"#et{i}", {"y": 0, "duration": 0.22, "ease": "bounce.out"}, t + 0.15 + i * 0.04)
        t += 2.6
    intro.fly_bee(st, ts, xy, D)
    return st


def audio(dst, jingle=JINGLE):
    n = int(D * sfx.SR)
    base = np.zeros((n, 2), np.float32)
    shouts = [(intro.load(os.path.join(VOICE, f)), t) for f, t in SHOUTS]
    quiet = [(t - 0.1, t + len(v) / sfx.SR + 0.05) for v, t in shouts]
    if jingle and os.path.exists(jingle):
        y = intro.load(jingle)[: n]
        fade = int(2.0 * sfx.SR)
        end = min(len(y), int(9.4 * sfx.SR))
        y = y[:end]
        y[-fade:] *= np.linspace(1, 0, fade)[:, None]
        duck = np.ones(len(y), np.float32)
        for a, b in quiet:
            duck[int(a * sfx.SR):int(b * sfx.SR)] = 0.25
        duck = np.convolve(duck, np.ones(4000) / 4000, mode="same").astype(np.float32)
        base[:len(y)] = y * duck[:, None] * 0.55
    ts, xy = bee_track()
    base += intro.buzz_track(n, ts, xy, quiet, D) * 0.16
    for v, t in shouts:
        i = int(t * sfx.SR)
        j = min(n, i + len(v))
        base[i:j] += v[: j - i]
    peak = np.abs(base).max()
    if peak > 0.98:
        base *= 0.98 / peak
    raw = dst.replace(".wav", "_base.wav")
    wavfile.write(raw, sfx.SR, (base * 32767).astype(np.int16))
    ev = [("pop", 0.2, 0.5), ("pop", 0.32, 0.5), ("boing", 0.3, 0.4), ("sparkle", SHOUTS[0][1] + 0.6, 0.6),
          ("pop", SHOUTS[1][1], 0.5), ("pop", SHOUTS[1][1] + 0.1, 0.5)]
    sfx.mix(raw, ev, dst, level=0.4)
    os.remove(raw)
    story4.loudnorm(dst, -11.0)
    return dst


def bee_track5():
    """in from the right, swoops down and taps the button as the kids shout again, then circles it"""
    ts = np.arange(0, D5 + 1e-6, 1 / FPS)
    bx, by, bw, bh = BTN
    t_orbit = TAP + 0.45
    keys = [(-0.3, 2250, 260), (0.0, 2120, 280), (0.9, 1700, 300), (1.6, 1500, 330), (TAP - 0.25, bx + 120, by - 190),
            (TAP, bx + 60, by - 120), (TAP + 0.2, bx + 160, by - 190), (t_orbit, bx + 430, by)]
    out = []
    for t in ts:
        if t <= t_orbit:
            out.append(intro._spline(keys, t))
        else:
            a = (t - t_orbit) / 2.4 * 2 * np.pi
            out.append((bx + 430 * np.cos(a), by + 170 * np.sin(a)))
    return ts, np.array(out)


def scene5():
    st = Stage(D5, unit_px=430, ground_y=1010)
    ts, xy = bee_track5()
    bx, by, bw, bh = BTN
    st.html.append('<div class="abs" id="eall" style="inset:0;opacity:0">'
                   '<div class="abs" style="inset:0;background:radial-gradient(circle at 50% 45%, #fff6b8 0%, #ffd84d 34%, #ffb21f 66%, #ff8a00 100%)"></div>'
                   '<div class="abs" id="erays" style="left:960px;top:470px;width:0;height:0">'
                   + "".join(f'<div class="abs" style="left:0;top:-60px;width:1500px;height:120px;transform-origin:0 50%;transform:rotate({k * 24}deg);'
                             'background:linear-gradient(90deg, rgba(255,255,255,.36), rgba(255,255,255,0));clip-path:polygon(0 50%, 100% 0, 100% 100%)"></div>'
                             for k in range(15)) +
                   '</div>'
                   '<div class="abs" style="left:-100px;top:760px;width:2120px;height:420px;'
                   'background:radial-gradient(ellipse at 50% 0%, #7fd65a 0%, #4cb83a 60%, #3a9e2e 100%);border-radius:50% 50% 0 0 / 30% 30% 0 0"></div>')
    st.html.append(f'<div class="abs" id="ebtn" style="left:{bx - bw / 2}px;top:{by - bh / 2}px;width:{bw}px;height:{bh}px;box-sizing:border-box;'
                   f'border:12px solid #fff;border-radius:{bh / 2}px;background:linear-gradient(180deg,#ff4a4a,#e01e1e);'
                   'box-shadow:0 14px 0 rgba(0,0,0,.18), 0 0 0 10px rgba(255,90,31,.35);z-index:45;display:flex;align-items:center;justify-content:center;'
                   f'transform-origin:{bw / 2}px {bh / 2}px;font-family:Rounded,sans-serif;font-size:104px;font-weight:700;color:#fff;letter-spacing:2px;'
                   'text-shadow:0 6px 0 rgba(0,0,0,.18)">SUBSCRIBE</div>')
    for i in range(8):                                    # sparkle burst when the bee taps it
        st.html.append(f'<div class="abs" id="esp{i}" style="left:{bx - 22}px;top:{by - 22}px;width:44px;height:44px;opacity:0;z-index:60">'
                       f'<svg viewBox="0 0 40 40" width="44" height="44"><path d="M20 0 L25 15 L40 20 L25 25 L20 40 L15 25 L0 20 L15 15 Z" '
                       f'fill="{build.RAIN[i % 6]}" stroke="#fff" stroke-width="2"/></svg></div>')
    st.html.append(f'<div class="abs" id="ecow" style="left:0;top:0;width:1920px;height:1080px;transform-origin:300px 930px">'
                   f'{build.cow(370, 300, 680, z=50)}</div>')
    notes = ((120, 720, 70, 0, -14, False), (520, 690, 76, 5, 12, True), (90, 930, 60, 3, -8, True), (585, 900, 64, 4, 10, False))
    for i, (x, y, sz, c, rr, d) in enumerate(notes):
        st.html.append(f'<div class="abs" id="en{i}" style="left:0;top:0;width:1920px;height:1080px;opacity:0">'
                       f'{build.note(x, y, sz, build.RAIN[c], rr, d)}</div>')
    st.html.append(f'<div class="abs" id="eword" style="left:0;top:0;width:1920px;height:1080px">'
                   f'{build.wordmark("Moosicland", 118, 1150, 850, 760, rot=-3)}</div>')
    letters = "".join(f'<span id="et{i}" style="display:inline-block;-webkit-text-stroke-color:{build.RAIN[i % 6]}">{ch}</span>'
                      for i, ch in enumerate(TITLE))
    st.html.append('<div class="abs" id="etitle" style="left:0;top:38px;width:1920px;text-align:center;z-index:80;font-family:Rounded,sans-serif;'
                   'font-size:170px;font-weight:700;line-height:1;color:#fff;-webkit-text-stroke:20px #ff5a1f;paint-order:stroke fill;'
                   f'text-shadow:0 14px 0 rgba(0,0,0,.2);transform:rotate(-2deg);white-space:nowrap;transform-origin:960px 100px">{letters}</div>')
    st.html.append('</div>')
    st.html.append(intro.BEE_HTML.replace("{svg}", intro.bee_svg()))

    st.tw("#eall", {"opacity": 1, "duration": 0.3, "ease": "power1.out"}, 0)
    st.tw("#erays", {"rotation": 30, "duration": D5, "ease": "none"}, 0)
    st.set("#ebtn", {"scale": 0}, 0)
    st.tw("#ebtn", {"scale": 1, "duration": 0.5, "ease": "back.out(2)"}, 0.45)
    for t in (1.3, 3.5, 4.3):                             # the button pulses: tap here
        st.tw("#ebtn", {"scale": 1.07, "duration": 0.2, "ease": "sine.out"}, t)
        st.tw("#ebtn", {"scale": 1, "duration": 0.35, "ease": "sine.in"}, t + 0.2)
    st.tw("#ebtn", {"scale": 0.86, "duration": 0.1, "ease": "power2.out"}, TAP)          # the bee taps it
    st.tw("#ebtn", {"scale": 1, "duration": 0.6, "ease": "elastic.out(1.3,0.4)"}, TAP + 0.1)
    for i in range(8):
        a = i / 8 * 2 * np.pi
        dx, dy = round(float(np.cos(a) * 420), 1), round(float(np.sin(a) * 200), 1)
        st.set(f"#esp{i}", {"opacity": 0, "x": 0, "y": 0, "scale": 0.4}, TAP)
        st.tw(f"#esp{i}", {"opacity": 1, "x": dx * 0.7, "y": dy * 0.7, "scale": 1.3, "rotation": 90, "duration": 0.35, "ease": "power2.out"}, TAP + 0.02)
        st.tw(f"#esp{i}", {"opacity": 0, "x": dx, "y": dy, "scale": 0.6, "duration": 0.45, "ease": "power1.in"}, TAP + 0.37)
    st.set("#ecow", {"scale": 0, "rotation": -15}, 0)
    st.tw("#ecow", {"scale": 1, "rotation": 0, "duration": 0.5, "ease": "back.out(2.2)"}, 0.25)
    t = 0.9
    while t < D5 - 0.3:
        st.tw("#ecow", {"y": -16, "rotation": 4, "duration": BEAT / 2, "ease": "sine.out"}, t)
        st.tw("#ecow", {"y": 0, "rotation": -4, "duration": BEAT / 2, "ease": "sine.in"}, t + BEAT / 2)
        t += BEAT
    for i in range(len(notes)):
        for k in range(2):
            t0 = 0.7 + i * 0.22 + k * 2.2
            st.set(f"#en{i}", {"opacity": 0, "y": 30, "scale": 0.6}, t0)
            st.tw(f"#en{i}", {"opacity": 1, "y": -20, "scale": 1, "duration": 0.4, "ease": "back.out(2)"}, t0)
            st.tw(f"#en{i}", {"opacity": 0, "y": -100, "duration": 0.5, "ease": "power1.in"}, t0 + 1.1)
    st.set("#eword", {"scale": 0, "transformOrigin": "1530px 910px"}, 0)
    st.tw("#eword", {"scale": 1, "duration": 0.5, "ease": "back.out(2)"}, 0.6)
    for i in range(len(TITLE)):
        st.set(f"#et{i}", {"scale": 0, "y": 60}, 0)
        st.tw(f"#et{i}", {"scale": 1, "y": 0, "duration": 0.35, "ease": "back.out(3)"}, SHOUTS5[0][1] + i * 0.05)
    for t in (TAP, 3.9):                                  # the title waves with the second shout and once more
        for i in range(len(TITLE)):
            st.tw(f"#et{i}", {"y": -26, "duration": 0.15, "ease": "power2.out"}, t + i * 0.04)
            st.tw(f"#et{i}", {"y": 0, "duration": 0.22, "ease": "bounce.out"}, t + 0.15 + i * 0.04)
    intro.fly_bee(st, ts, xy, D5)
    return st


def audio5(dst, jingle=JINGLE):
    n = int(D5 * sfx.SR)
    base = np.zeros((n, 2), np.float32)
    shouts = [(intro.load(os.path.join(VOICE, f)), t) for f, t in SHOUTS5]
    quiet = [(t - 0.1, t + len(v) / sfx.SR + 0.05) for v, t in shouts]
    if jingle and os.path.exists(jingle):
        y = intro.load(jingle)[: n]
        fade = int(1.4 * sfx.SR)
        end = min(len(y), int(4.7 * sfx.SR))
        y = y[:end]
        y[-fade:] *= np.linspace(1, 0, fade)[:, None]
        duck = np.ones(len(y), np.float32)
        for a, b in quiet:
            duck[int(a * sfx.SR):int(b * sfx.SR)] = 0.25
        duck = np.convolve(duck, np.ones(4000) / 4000, mode="same").astype(np.float32)
        base[:len(y)] = y * duck[:, None] * 0.55
    ts, xy = bee_track5()
    base += intro.buzz_track(n, ts, xy, quiet, D5) * 0.16
    for v, t in shouts:
        i = int(t * sfx.SR)
        j = min(n, i + len(v))
        base[i:j] += v[: j - i]
    peak = np.abs(base).max()
    if peak > 0.98:
        base *= 0.98 / peak
    raw = dst.replace(".wav", "_base.wav")
    wavfile.write(raw, sfx.SR, (base * 32767).astype(np.int16))
    ev = [("pop", 0.25, 0.5), ("boing", 0.45, 0.4), ("sparkle", SHOUTS5[0][1] + 0.6, 0.5),
          ("pop", TAP, 0.6), ("sparkle", TAP + 0.05, 0.7)]
    sfx.mix(raw, ev, dst, level=0.4)
    os.remove(raw)
    story4.loudnorm(dst, -11.0)
    return dst


def main():
    a = sys.argv[1:]
    short = "--short" in a
    a = [x for x in a if x != "--short"]
    jingle = a[0] if a else JINGLE
    name = "endscreen5" if short else "endscreen"
    work = WORK + ("5" if short else "")
    os.makedirs(OUT, exist_ok=True)
    wav = (audio5 if short else audio)(os.path.join(OUT, name + ".wav"), jingle)
    st = (scene5 if short else scene)()
    css = ".actor svg{width:100%;height:100%;overflow:visible}html,body,#root{background:#fff!important}"
    st.write(work, name, audio=wav, extra_css=css, fonts_from=story4.FONT)
    dst = os.path.join(OUT, name + ".mp4")
    rc = subprocess.run(f'{story4.HF} render -o "{dst}" > render.log 2>&1', cwd=work, shell=True).returncode
    print(name, "OK" if rc == 0 and os.path.exists(dst) else f"FAILED rc={rc} (see {work}/render.log)", dst)


if __name__ == "__main__":
    main()
