"""Overnight song queue: for each video folder, make takes until one sings >= 90 % of the lyric words.

    python song_queue.py "videos/A" "videos/B" ...
Per take: ACE-Step (planner LM on) + faster-whisper word times. If Whisper skipped the start (a known
faster-whisper habit on long songs), the first 40 s are transcribed again on their own and merged in.
The winning take's song.wav / words.json are copied into the video folder. Log: <folder>/takes.log
"""
import difflib, json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import make_video as mv  # noqa: E402

SEEDS = [21, 5, 77]
GOOD = float(os.environ.get("QGOOD", "0.90"))
SONG_LOCK = os.path.join(ROOT, "song.lock")      # held while a take generates
RENDER_LOCK = os.path.join(ROOT, "render.lock")  # held by cartoon/produce4.py while a video renders


def lock_alive(path):
    """True if the lock file exists and the process that wrote it is still running"""
    import psutil
    try:
        return psutil.pid_exists(int(open(path).read().strip() or 0))
    except (OSError, ValueError):
        return False


def take_lock():
    """16 GB is not enough for a song and a render at once: wait for the render to finish, then hold song.lock"""
    import time
    while True:
        while lock_alive(RENDER_LOCK):
            time.sleep(30)
        open(SONG_LOCK, "w").write(str(os.getpid()))
        time.sleep(2)
        if not lock_alive(RENDER_LOCK):
            return
        os.remove(SONG_LOCK)            # both started at once: back off
        time.sleep(45)


def drop_lock():
    try:
        os.remove(SONG_LOCK)
    except OSError:
        pass


def score(folder, words):
    lyr = [t for ln in mv.lyric_lines(open(os.path.join(folder, "lyrics.txt"), encoding="utf-8").read()) for t in mv.tokens(ln)]
    heard = [mv.tokens(w["w"])[0] for w in words if mv.tokens(w["w"])]
    sm = difflib.SequenceMatcher(a=lyr, b=heard, autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks()) / len(lyr)


def fix_head(take, lyrics_text):
    """re-transcribe the first 40 s with the opening lyrics as prompt; merge"""
    from faster_whisper import WhisperModel
    head = os.path.join(take, "head.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(take, "song.wav"), "-t", "40", head], check=True)
    plain = " ".join(l for l in lyrics_text.splitlines() if l.strip() and not l.startswith("["))
    m = WhisperModel("medium.en", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(head, language="en", word_timestamps=True, condition_on_previous_text=False, vad_filter=False,
                           initial_prompt=plain[:400])
    hw = [{"w": w.word.strip(), "s": round(float(w.start), 2), "e": round(float(w.end), 2)} for s in segs for w in (s.words or [])]
    cut = 34.0
    orig = json.load(open(os.path.join(take, "words.json"), encoding="utf-8"))
    merged = [w for w in hw if w["s"] < cut] + [w for w in orig if w["s"] >= cut]
    return merged


def seconds_for(folder):
    """song length: <folder>/seconds.txt if there is one (wordier songs need longer), else QSECONDS or 150"""
    p = os.path.join(folder, "seconds.txt")
    return open(p).read().strip() if os.path.exists(p) else os.environ.get("QSECONDS", "150")


def log(folder, msg):
    print(msg, flush=True)
    with open(os.path.join(folder, "takes.log"), "a", encoding="utf-8") as f:
        f.write(msg + "\n")


def run(folder):
    lyrics_text = open(os.path.join(folder, "lyrics.txt"), encoding="utf-8").read()
    best = (0, None, None)
    for seed in SEEDS:
        take = os.path.join(folder, f"take_{seed}")
        os.makedirs(take, exist_ok=True)
        for f in ("lyrics.txt", "style.txt"):
            shutil.copy(os.path.join(folder, f), take)
        if not os.path.exists(os.path.join(take, "words.json")):
            env = dict(os.environ, SEED=str(seed), ACE15_LM="acestep-5Hz-lm-0.6B", SONG_SECONDS=seconds_for(folder), ACE_CPU_BF16="1",
                       ACESTEP_GENERATION_TIMEOUT="7200", PYTHONIOENCODING="utf-8")
            for attempt in range(3):     # an out-of-memory crash is worth another go
                take_lock()
                try:
                    with open(os.path.join(take, "log.txt"), "w", encoding="utf-8") as lf:
                        rc = subprocess.run([sys.executable, "local_song15.py", take], cwd=ROOT, env=env, stdout=lf,
                                            stderr=subprocess.STDOUT).returncode
                finally:
                    drop_lock()
                if rc == 0 and os.path.exists(os.path.join(take, "words.json")):
                    break
                log(folder, f"take {seed}: attempt {attempt + 1} failed rc={rc}")
            if rc != 0 or not os.path.exists(os.path.join(take, "words.json")):
                log(folder, f"take {seed}: generation failed rc={rc}")
                continue
        words = json.load(open(os.path.join(take, "words.json"), encoding="utf-8"))
        sc = score(folder, words)
        if sc < GOOD:
            merged = fix_head(take, lyrics_text)
            sc2 = score(folder, merged)
            if sc2 > sc:
                shutil.copy(os.path.join(take, "words.json"), os.path.join(take, "words_whisper_orig.json"))
                json.dump(merged, open(os.path.join(take, "words.json"), "w"), indent=1)
                sc = sc2
        log(folder, f"take {seed}: {sc:.0%} of lyric words")
        if sc > best[0]:
            best = (sc, take, seed)
        if sc >= GOOD:
            break
    if best[1]:
        for f in ("song.wav", "words.json"):
            shutil.copy(os.path.join(best[1], f), os.path.join(folder, f))
        log(folder, f"CHOSEN take {best[2]} ({best[0]:.0%})")
    else:
        log(folder, "NO TAKE")
    log(folder, "DONE")


if __name__ == "__main__":
    import time
    for d in sys.argv[1:]:
        run(os.path.join(ROOT, d))
        time.sleep(90)      # let the video producer start a render before the next song
