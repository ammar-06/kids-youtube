"""Put the Moosicland intro in front of the main videos (not the Shorts: an intro there loses viewers).

    python branding/add_intro.py            every folder in "youtube posting"
    python branding/add_intro.py 25 29 30   only these numbers

Safe to rerun: branding/intro_done.json remembers each finished file (size + mtime), so a video gets the intro once,
and a video that was remade since (new file) gets it again. The original is kept in no_intro/<folder>.mp4.
The posting sheet's chapter times after 0:00 are moved later by the intro length.
"""
import json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
POST = os.path.join(ROOT, "youtube posting")
INTRO = os.path.join(HERE, "out", "intro.mp4")
BACKUP = os.path.join(ROOT, "no_intro")
DONE = os.path.join(HERE, "intro_done.json")


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip() or 0)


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


def add(folder, done, intro_len):
    base = folder.split(". ", 1)[1]
    mp4 = os.path.join(POST, folder, base + ".mp4")
    if not os.path.exists(mp4):
        return "missing"
    if done.get(folder) == stamp(mp4):
        return "already has intro"
    os.makedirs(BACKUP, exist_ok=True)
    shutil.copy2(mp4, os.path.join(BACKUP, folder + ".mp4"))
    tmp = mp4[:-4] + ".intro_tmp.mp4"
    rc = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", INTRO, "-i", mp4, "-filter_complex",
                         "[0:v]fps=30,format=yuv420p,setsar=1[v0];[1:v]fps=30,format=yuv420p,setsar=1[v1];"
                         "[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[1:a]aresample=48000,aformat=channel_layouts=stereo[a1];"
                         "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]",
                         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", tmp]).returncode
    want = dur(os.path.join(BACKUP, folder + ".mp4")) + intro_len
    if rc or abs(dur(tmp) - want) > 0.3:
        if os.path.exists(tmp):
            os.remove(tmp)
        return f"FAILED (rc={rc})"
    os.replace(tmp, mp4)
    txt = os.path.join(POST, folder, base + ".txt")
    if os.path.exists(txt):
        shift_chapters(txt, intro_len)
    done[folder] = stamp(mp4)
    json.dump(done, open(DONE, "w"), indent=1)
    return "intro added"


def main():
    nums = set(sys.argv[1:])
    done = json.load(open(DONE)) if os.path.exists(DONE) else {}
    intro_len = dur(INTRO)
    folders = sorted((f for f in os.listdir(POST) if re.match(r"\d+\. ", f)), key=lambda f: int(f.split(".")[0]))
    for f in folders:
        if nums and f.split(".")[0] not in nums:
            continue
        print(f, "->", add(f, done, intro_len), flush=True)


if __name__ == "__main__":
    main()
