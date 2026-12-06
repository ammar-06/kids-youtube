"""Unattended: for videos 7-30 in order, wait until the song queue has finished that song (takes.log says DONE),
then make the video, the Short, the thumbnail and the posting sheet. Already-finished videos are skipped.

    python cartoon/produce4.py [songsN] [first_key] [+ redo_key ...]   (default songs4; number = index + songsN.START)   (redo keys are made again at the end, even if finished)
Log: produce4.log in the repo root.
"""
import os, sys, time, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import songs4  # noqa: E402
import story4  # noqa: E402

LOG = os.path.join(ROOT, "produce4.log")
RENDER_LOCK = os.path.join(ROOT, "render.lock")   # 16 GB fits a render or a song, not both (see song_queue.py)
SONG_LOCK = os.path.join(ROOT, "song.lock")


def lock_alive(path):
    import psutil
    try:
        return psutil.pid_exists(int(open(path).read().strip() or 0))
    except (OSError, ValueError):
        return False


def take_lock():
    while True:
        while lock_alive(SONG_LOCK):
            time.sleep(20)
        open(RENDER_LOCK, "w").write(str(os.getpid()))
        time.sleep(2)
        if not lock_alive(SONG_LOCK):
            return
        os.remove(RENDER_LOCK)
        time.sleep(30)


def drop_lock():
    try:
        os.remove(RENDER_LOCK)
    except OSError:
        pass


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


def main(first=None, redo=(), mod="songs4"):
    import importlib
    songs = importlib.import_module(mod)
    start = getattr(songs, "START", 7)
    items = [(k, f"{i + start}. {t}") for i, (k, t) in enumerate(songs.ORDER)]
    names = dict(items)
    if first:
        items = items[[k for k, _ in items].index(first):]
    items += [(k, names[k]) for k in redo]
    todo = []
    for n, (key, post) in enumerate(items):
        if finished(post) and n < len(items) - len(redo):
            log(f"skip {post} (already done)")
        else:
            todo.append((key, post))
    while todo:
        ready = [(k, p) for k, p in todo if song_ready(songs.SPECS[k]["folder"])]
        if not ready:                     # a song that failed is waiting for its redo; do whichever is ready first
            time.sleep(20)
            continue
        key, post = ready[0]
        take_lock()
        todo.remove((key, post))
        importlib.reload(story4)          # pick up engine fixes made while this runs
        importlib.reload(songs4)
        songs = importlib.reload(songs)
        spec = songs.SPECS[key]
        chosen = [l for l in open(os.path.join(spec["folder"], "takes.log"), encoding="utf-8") if "CHOSEN" in l or "NO TAKE" in l]
        log(f"start {post}: {chosen[-1].strip() if chosen else '?'}")
        try:
            for attempt in (1, 2):
                try:
                    ok = story4.make(f"{mod}:{key}", post)
                    if ok:
                        import subprocess
                        subprocess.run([sys.executable, os.path.join(HERE, "loud_fix.py"), post.split(".")[0]])
                        # Moosicland intro + corner badge + 5 s bye + end screen (main video only; Shorts stay as they are)
                        subprocess.run([sys.executable, os.path.join(ROOT, "branding", "add_intro.py"), post.split(".")[0]])
                    log(f"{'done' if ok else 'RENDER FAILED'} {post} (attempt {attempt})")
                    if ok and finished(post):
                        break
                except Exception:   # noqa: BLE001  log and carry on with the next video
                    log(f"ERROR {post} (attempt {attempt})\n" + traceback.format_exc())
        finally:
            drop_lock()
    log("ALL DONE")


if __name__ == "__main__":
    a = sys.argv[1:]
    mod = a.pop(0) if a and a[0].startswith("songs") else "songs4"
    redo = a[a.index("+") + 1:] if "+" in a else []
    a = a[:a.index("+")] if "+" in a else a
    main(a[0] if a else None, redo, mod)
