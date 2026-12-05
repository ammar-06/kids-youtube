"""Unattended: for videos 7-30 in order, wait until the song queue has finished that song (takes.log says DONE),
then make the video, the Short, the thumbnail and the posting sheet. Already-finished videos are skipped.

    python cartoon/produce4.py [first_key] [+ redo_key ...]   (redo keys are made again at the end, even if finished)
Log: produce4.log in the repo root.
"""
import os, sys, time, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import songs4  # noqa: E402
import story4  # noqa: E402

LOG = os.path.join(ROOT, "produce4.log")


def log(msg):
    line = time.strftime("%H:%M:%S ") + msg
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def song_ready(folder):
    p = os.path.join(folder, "takes.log")
    return os.path.exists(p) and "DONE" in open(p, encoding="utf-8").read() and os.path.exists(os.path.join(folder, "words.json"))


def finished(post):
    d = os.path.join(ROOT, "youtube posting", post)
    base = post.split(". ", 1)[1]
    need = [base + ".mp4", base + " - Short.mp4", base + ".txt", "thumbnail.jpg"]
    return all(os.path.exists(os.path.join(d, f)) and os.path.getsize(os.path.join(d, f)) > 1000 for f in need)


def main(first=None, redo=()):
    import importlib
    items = [(k, f"{i + 7}. {t}") for i, (k, t) in enumerate(songs4.ORDER)]
    names = dict(items)
    if first:
        items = items[[k for k, _ in items].index(first):]
    items += [(k, names[k]) for k in redo]
    for n, (key, post) in enumerate(items):
        importlib.reload(story4)          # pick up engine fixes made while this runs
        importlib.reload(songs4)
        spec = songs4.SPECS[key]
        if finished(post) and n < len(items) - len(redo):
            log(f"skip {post} (already done)")
            continue
        while not song_ready(spec["folder"]):
            time.sleep(60)
        chosen = [l for l in open(os.path.join(spec["folder"], "takes.log"), encoding="utf-8") if "CHOSEN" in l or "NO TAKE" in l]
        log(f"start {post}: {chosen[-1].strip() if chosen else '?'}")
        for attempt in (1, 2):
            try:
                ok = story4.make(f"songs4:{key}", post)
                if ok:
                    import subprocess
                    subprocess.run([sys.executable, os.path.join(HERE, "loud_fix.py"), post.split(".")[0]])
                log(f"{'done' if ok else 'RENDER FAILED'} {post} (attempt {attempt})")
                if ok and finished(post):
                    break
            except Exception:   # noqa: BLE001  log and carry on with the next video
                log(f"ERROR {post} (attempt {attempt})\n" + traceback.format_exc())
    log("ALL DONE")


if __name__ == "__main__":
    a = sys.argv[1:]
    redo = a[a.index("+") + 1:] if "+" in a else []
    a = a[:a.index("+")] if "+" in a else a
    main(a[0] if a else None, redo)
