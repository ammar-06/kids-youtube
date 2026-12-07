"""Brand the main videos (not the Shorts: an intro there loses viewers):
the Moosicland intro in front, the Moosicland badge (cow + name) in the freer top corner of the song,
the "Bye bye, friends!" ending cut to 5 s, then the 10 s end screen (room for YouTube's end-screen boxes).

    python branding/add_intro.py            every folder in "youtube posting"
    python branding/add_intro.py 25 29 30   only these numbers
    python branding/add_intro.py --redo 1   build video 1 again from its saved original (after changing the intro/badge)

Safe to rerun: branding/intro_done.json remembers each finished file (size + mtime), so a video gets the intro once,
and a video that was remade since (new file) gets it again. The original is kept in no_intro/<folder>.mp4.
The posting sheet's chapter times after 0:00 are moved later by the intro length.
"""
import json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
POST = os.path.join(ROOT, "youtube posting")
INTRO = os.path.join(HERE, "out", "intro.mp4")
BADGE = os.path.join(HERE, "out", "badge.png")     # python branding/build.py badge
ENDSCREEN = os.path.join(HERE, "out", "endscreen5.mp4")  # python branding/endscreen.py --short (made-for-kids: no clickable end screens)
BYE_KEEP = 5.0                                      # seconds of "Bye bye, friends!" to keep
BADGE_W, BADGE_M, BADGE_ALPHA = 240, 14, 0.95     # badge.png has 24 px of shadow padding around it
BACKUP = os.path.join(ROOT, "no_intro")
DONE = os.path.join(HERE, "intro_done.json")


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip() or 0)


def lufs(p):
    out = subprocess.run(["ffmpeg", "-nostdin", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", out)
    return float(m[-1]) if m else None


TARGET = -12.0                                     # the videos' loudness (the intro is a little louder)


def busy(fr, x, y, w, h):
    """share of sampled frames where this box is not plain background (edges, or the yellow sun)"""
    c = fr[:, y // 2:(y + h) // 2, x // 2:(x + w) // 2].astype("float32")
    g = c.mean(3)
    ed = ((abs(g[:, 1:, :-1] - g[:, :-1, :-1]) + abs(g[:, :-1, 1:] - g[:, :-1, :-1])) > 40).mean((1, 2))
    sun = ((c[..., 0] > 200) & (c[..., 1] > 150) & (c[..., 2] < 110)).mean((1, 2))
    return float(((ed > 0.02) | (sun > 0.05)).mean())


def bye_time(video, look=70, fps=2):
    """when the "Bye bye, friends!" title appears (it stays to the end), or None.
    The title is pink outline right around pure-white letters; sunset clouds are pink too but never next to pure white."""
    import numpy as np
    d = dur(video)
    t0 = max(0.0, d - look)
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t0:.2f}", "-i", video, "-vf",
                          f"fps={fps},crop=1520:220:200:320", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 220, 1520, 3).astype(np.int16)
    on = []
    for f in fr:
        r, g, b = f[..., 0], f[..., 1], f[..., 2]
        pink = (r > 215) & (g > 55) & (g < 150) & (b > 100) & (b < 190) & (r - g > 90)
        white = (r > 245) & (g > 245) & (b > 245)
        near = white.copy()
        for dy, dx in ((0, 4), (0, -4), (4, 0), (-4, 0), (0, 8), (0, -8), (8, 0), (-8, 0)):
            near |= np.roll(np.roll(white, dy, 0), dx, 1)
        on.append((pink & near).mean() > 0.004)
    k = len(on) - 1
    while k >= 0 and not on[k] and k > len(on) - 3 * fps:   # the last second or so may fade out
        k -= 1
    if k < 0 or not on[k]:
        return None
    while k > 0 and (on[k - 1] or (k > 1 and on[k - 2])):
        k -= 1
    return t0 + k / fps


def corner(video):
    """top-left unless the top-right is clearly freer (the sun, bunting, etc. sit in the top-left)"""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", video, "-vf", "fps=1/6,scale=960:540",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 540, 960, 3)
    w, h = BADGE_W, int(BADGE_W * 0.8)
    tl, tr = busy(fr, 20, 20, w, h), busy(fr, 1900 - w, 20, w, h)
    return ("TR" if tr < tl - 0.08 else "TL"), tl, tr


def stamp(p):
    s = os.stat(p)
    return [s.st_size, int(s.st_mtime)]


def shift_chapters(txt, by):
    def fix(m):
        t = int(m.group(1)) * 60 + int(m.group(2))
        if t == 0:
            return m.group(0)
        t = int(t + by + 0.5)
        return f"{t // 60}:{t % 60:02d}{m.group(3)}"
    s = open(txt, encoding="utf-8").read()
    s2 = re.sub(r"(?m)^(\d+):(\d{2})(\s)", fix, s)
    open(txt, "w", encoding="utf-8").write(s2)


def save_done(folder, st):
    """read-modify-write, so two runs at once (the batch and produce4) never drop each other's records"""
    d = json.load(open(DONE)) if os.path.exists(DONE) else {}
    d[folder] = st
    tmp = DONE + f".{os.getpid()}.tmp"
    json.dump(d, open(tmp, "w"), indent=1)
    os.replace(tmp, DONE)


def add(folder, done, intro_len, redo=False):
    base = folder.split(". ", 1)[1]
    mp4 = os.path.join(POST, folder, base + ".mp4")
    if not os.path.exists(mp4):
        return "missing"
    orig = os.path.join(BACKUP, folder + ".mp4")
    processed = done.get(folder) == stamp(mp4)
    if processed and not redo:
        return "already has intro"
    if processed and not os.path.exists(orig):
        return "FAILED (no saved original to redo from)"
    if not processed and os.path.exists(orig) and dur(mp4) > dur(orig) + intro_len - 1:
        processed = True                               # already branded (its record was lost): never brand it twice
        if not redo:
            save_done(folder, stamp(mp4))
            return "already has intro"
    if not processed:                                  # a new or remade video: keep it as the original
        os.makedirs(BACKUP, exist_ok=True)
        shutil.copy2(mp4, orig)
    tmp = mp4[:-4] + ".intro_tmp.mp4"
    side, tl, tr = corner(orig)
    bx = BADGE_M if side == "TL" else f"W-w-{BADGE_M}"
    lu = lufs(orig)                                    # the oldest videos are quieter: bring them up to the rest
    lift = f"volume={TARGET - lu:.1f}dB,alimiter=limit=0.8:level=false," if lu is not None and lu < TARGET - 1 else ""
    full = dur(orig)
    bye = bye_time(orig)
    cut = min(full, bye + BYE_KEEP) if bye is not None else full
    end_len = dur(ENDSCREEN) if os.path.exists(ENDSCREEN) else 0
    ends = ["-i", ENDSCREEN] if end_len else []
    tail = (f"[3:v]fps=30,format=yuv420p,setsar=1[v2];[3:a]aresample=48000,aformat=channel_layouts=stereo[a2];"
            "[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a]") if end_len else "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]"
    rc = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", INTRO, "-i", orig, "-loop", "1", "-i", BADGE] + ends +
                        ["-filter_complex",
                         f"[2:v]scale={BADGE_W}:-1,format=rgba,colorchannelmixer=aa={BADGE_ALPHA},fade=in:st=0.3:d=0.6:alpha=1[bd];"
                         f"[1:v]trim=0:{cut:.3f},setpts=PTS-STARTPTS,fps=30,format=yuv420p,setsar=1[m];"
                         f"[m][bd]overlay={bx}:{BADGE_M - 6}:shortest=1,fade=out:st={cut - 0.6:.3f}:d=0.6:color=white,format=yuv420p[v1];"
                         "[0:v]fps=30,format=yuv420p,setsar=1[v0];"
                         "[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];"
                         f"[1:a]atrim=0:{cut:.3f},asetpts=PTS-STARTPTS,{lift}afade=out:st={cut - 1.2:.3f}:d=1.2,"
                         "aresample=48000,aformat=channel_layouts=stereo[a1];" + tail,
                         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", tmp]).returncode
    want = intro_len + cut + end_len
    if rc or abs(dur(tmp) - want) > 0.3:
        if os.path.exists(tmp):
            os.remove(tmp)
        return f"FAILED (rc={rc})"
    os.replace(tmp, mp4)
    txt = os.path.join(POST, folder, base + ".txt")
    if os.path.exists(txt) and not processed:          # a redo keeps the already-shifted chapters
        shift_chapters(txt, intro_len)
    done[folder] = stamp(mp4)
    save_done(folder, done[folder])
    if os.path.exists(txt):                            # emojis, title length, AI-use answer, real length
        try:
            import emojify
            emojify.process(txt)
        except Exception as e:                         # the video is fine; the sheet can be fixed later
            print(folder, "emojify failed:", e, flush=True)
    return (f"done: {intro_len:.0f} s intro + {cut:.1f} s song (bye at {bye if bye is None else round(bye, 1)}, was {full:.0f} s) + "
            f"{end_len:.0f} s end screen; badge {side} (busy TL {tl:.0%} / TR {tr:.0%}); loudness {lu} -> {TARGET if lift else lu}")


def main():
    redo = "--redo" in sys.argv
    nums = set(a for a in sys.argv[1:] if a != "--redo")
    done = json.load(open(DONE)) if os.path.exists(DONE) else {}
    intro_len = dur(INTRO)
    folders = sorted((f for f in os.listdir(POST) if re.match(r"\d+\. ", f)), key=lambda f: int(f.split(".")[0]))
    for f in folders:
        if nums and f.split(".")[0] not in nums:
            continue
        print(f, "->", add(f, done, intro_len, redo), flush=True)


if __name__ == "__main__":
    main()
