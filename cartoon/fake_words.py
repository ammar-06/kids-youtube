"""Placeholder word timings for testing a song builder before the real song exists.
    python cartoon/fake_words.py "videos/X" cartoon3d/test_src_X
"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import make_video as mv
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
shutil.copy(os.path.join(src, "lyrics.txt"), dst)
shutil.copy(os.path.join("videos", "2026-11-29 - Move With Me", "song.wav"), dst)
t, out = 1.0, []
for ln in mv.lyric_lines(open(os.path.join(src, "lyrics.txt"), encoding="utf-8").read()):
    for w in ln.split():
        out.append({"w": w, "s": round(t, 2), "e": round(t + 0.4, 2)})
        t += 0.45
    t += 1.3
json.dump(out, open(os.path.join(dst, "words.json"), "w"))
print("fake words up to", round(t, 1))
