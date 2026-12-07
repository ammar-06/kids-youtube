"""Run a command while holding render.lock, so it never renders alongside a song or another video (16 GB RAM).

    python branding/with_render_lock.py python branding/endscreen.py --short
"""
import os, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "cartoon"))
import produce4 as p  # noqa: E402

while True:
    while p.lock_alive(p.SONG_LOCK) or p.lock_alive(p.RENDER_LOCK):
        time.sleep(20)
    open(p.RENDER_LOCK, "w").write(str(os.getpid()))
    time.sleep(2)
    if not p.lock_alive(p.SONG_LOCK) and open(p.RENDER_LOCK).read().strip() == str(os.getpid()):
        break
    time.sleep(30)
try:
    rc = subprocess.run(sys.argv[1:], cwd=ROOT).returncode
finally:
    if open(p.RENDER_LOCK).read().strip() == str(os.getpid()):
        p.drop_lock()
sys.exit(rc)
