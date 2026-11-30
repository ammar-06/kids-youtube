"""Finish a family-song video once its song is chosen.

    python finish_video.py prep   touch_your_nose     # build + beats + key-frame snapshots (to check)
    python finish_video.py render touch_your_nose "3. Touch Your Nose" nose
        -> renders main + Short + thumbnail into "youtube posting/3. Touch Your Nose/"
"""
import importlib, json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "cartoon"))
sys.path.insert(0, ROOT)
import family_song as fs  # noqa: E402
import make_video as mv  # noqa: E402

HF = "npx --yes hyperframes@0.9.40"


def sh(cmd, cwd):
    print(">", cmd, flush=True)
    return subprocess.run(cmd, cwd=cwd, shell=True).returncode


def prep(modname):
    m = importlib.import_module(modname)
    spec = m.SPEC
    if os.path.isdir(os.path.join(spec["out"], "beats")):
        shutil.rmtree(os.path.join(spec["out"], "beats"))
    fs.build(spec, "h")
    sh(f"{HF} beats > beats.log 2>&1", spec["out"])
    fs.build(spec, "h")
    T = mv.time_lines(mv.lyric_lines(open(os.path.join(spec["folder"], "lyrics.txt"), encoding="utf-8").read()),
                      json.load(open(os.path.join(spec["folder"], "words.json"), encoding="utf-8")), 150)
    at = ",".join(f"{(T[i]['start'] + T[i]['end']) / 2:.2f}" for i in (0, 1, 3, 4, 7, 9, 11, 12, 15, 16, 23, 24, 27, 28, 35, 37))
    at += f",{T[-1]['end'] + 2.0:.2f}"
    sh(f"{HF} snapshot --at {at} --no-end -o snap --timeout 150000", spec["out"])


def render(modname, folder_name, thumb_kind):
    m = importlib.import_module(modname)
    spec = m.SPEC
    dst = os.path.join(ROOT, "youtube posting", folder_name)
    os.makedirs(dst, exist_ok=True)
    title = folder_name.split(". ", 1)[1]
    sh(f'{HF} render -o "{os.path.join(dst, title + ".mp4")}" > render.log 2>&1', spec["out"])
    fs.build(spec, "v", short=True)
    sh(f'{HF} render -o "{os.path.join(dst, title + " - Short.mp4")}" > render.log 2>&1', spec["out"] + "_short")
    import thumbs
    shutil.copy(thumbs.make(thumb_kind), os.path.join(dst, "thumbnail.jpg"))
    print("DONE", dst, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "prep":
        prep(sys.argv[2])
    else:
        render(sys.argv[2], sys.argv[3], sys.argv[4])
