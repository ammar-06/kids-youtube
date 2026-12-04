"""Background QA: render every look (mirrors included), measure motion and brightness, make contact sheets.

    python cartoon/qa_bg.py plan                 -> cartoon3d/qabg/jobs.json (chunks of 40 looks, per pack)
    python cartoon/qa_bg.py run [workers]        -> renders + metrics per chunk (resumable)
    python cartoon/qa_bg.py report               -> cartoon3d/qabg/report.md + sheets list per pack
Each look is a 2-second shot; frames at 0.9 s and 1.8 s into the shot are compared (motion) and measured (brightness).
Flags: still (under 0.4 % of the picture moves), night_bright (night not clearly darker than the same look by day),
twin (the two arrangements of a theme look almost the same), error.
"""
import concurrent.futures as cf, glob, json, os, re, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
QA = os.path.join(ROOT, "cartoon3d", "qabg")
SH = 2.0
CHUNK = 40


def plan():
    import library4, bgkit
    by_pack = {}
    for look in bgkit.looks():
        by_pack.setdefault(bgkit.THEMES[look[0]]["fn"].__module__, []).append(look)
    jobs = []
    for pack, looks in by_pack.items():
        for i in range(0, len(looks), CHUNK):
            jobs.append(dict(out=os.path.join(QA, f"{pack}_{i // CHUNK:03d}"), pack=pack, looks=looks[i:i + CHUNK]))
    os.makedirs(QA, exist_ok=True)
    json.dump(jobs, open(os.path.join(QA, "jobs.json"), "w"), indent=0)
    print(len(jobs), "jobs", {k: len(v) for k, v in by_pack.items()})


def build(job):
    import library4, bgkit
    from story2d import Story
    looks = job["looks"]
    sb = Story(len(looks) * SH, "h")
    errs = {}
    for i, (n, t, w, l) in enumerate(looks):
        p = f"b{i}_"
        try:
            back, front, anim = bgkit.build(n, t, w, l, p)
        except Exception as e:                  # noqa: BLE001
            errs[i] = f"{type(e).__name__}: {e}"
            back, front, anim = '<svg width="1920" height="1080"></svg>', "", (lambda st, a, b: None)
        sb.shot(i * SH, i * SH + SH, back, front, trans="wipe")
        anim(sb.st, i * SH - 0.6, i * SH + SH)
    out = job["out"]
    shutil.rmtree(out, ignore_errors=True)
    sb.write(out, "bg qa", None, "", os.path.join(ROOT, "assets", "fonts", "Fredoka.ttf"))
    p = os.path.join(out, "index.html")
    s = open(p, encoding="utf-8").read().replace('data-fps="30"', 'data-fps="5"')
    open(p, "w", encoding="utf-8").write(s)
    return errs


def one(job):
    out = job["out"]
    if os.path.exists(os.path.join(out, "metrics.json")):
        return out, "skip"
    t = time.time()
    errs = build(job)
    subprocess.run("npx --yes hyperframes@0.9.40 render -o qa.mp4", cwd=out, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    fd = os.path.join(out, "frames")
    os.makedirs(fd, exist_ok=True)
    sel = "+".join(f"eq(n\\,{int(round((i * SH + off) * 5))})" for i in range(len(job["looks"])) for off in (0.4, 1.4))
    subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(out, "qa.mp4"), "-vf", f"select='{sel}',scale=480:-1", "-fps_mode", "passthrough",
                    os.path.join(fd, "f%04d.png")])
    measure(job, errs)
    try:
        os.remove(os.path.join(out, "qa.mp4"))
    except OSError:
        pass
    return out, f"{time.time() - t:.0f}s"


def measure(job, errs):
    import numpy as np
    from PIL import Image
    out = job["out"]
    fr = sorted(glob.glob(os.path.join(out, "frames", "f*.png")))
    res = []
    for i, look in enumerate(job["looks"]):
        r = dict(look=look)
        if i in errs:
            r["error"] = errs[i]
        if 2 * i + 1 < len(fr):
            a = np.asarray(Image.open(fr[2 * i]).convert("RGB")).astype(np.int16)
            b = np.asarray(Image.open(fr[2 * i + 1]).convert("RGB")).astype(np.int16)
            d = np.abs(a - b).sum(axis=2)
            r["motion"] = float((d > 30).mean())
            r["lum"] = float((0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]).mean())
            r["frame"] = fr[2 * i + 1]
        res.append(r)
    json.dump(res, open(os.path.join(out, "metrics.json"), "w"), indent=0)


def run(workers=2):
    jobs = json.load(open(os.path.join(QA, "jobs.json")))
    with cf.ThreadPoolExecutor(workers) as ex:
        for k, (out, st) in enumerate(ex.map(one, jobs)):
            print(f"[{k + 1}/{len(jobs)}] {os.path.basename(out)} {st}", flush=True)


def report():
    import numpy as np
    from PIL import Image, ImageDraw
    rows = []
    for mf in sorted(glob.glob(os.path.join(QA, "*", "metrics.json"))):
        pack = os.path.basename(os.path.dirname(mf)).rsplit("_", 1)[0]
        for r in json.load(open(mf)):
            r["pack"] = pack
            rows.append(r)
    key = {tuple(r["look"]): r for r in rows}
    flags = []
    for r in rows:
        n, t, w, l = r["look"]
        f = []
        if "error" in r:
            f.append("error " + r["error"])
        if r.get("motion", 1) < 0.004:
            f.append(f"still({r['motion'] * 100:.2f}%)")
        if t == "night":
            day = key.get((n, "day", w, l)) or key.get((n, "day", "clear", l))
            if day and "lum" in day and r.get("lum", 0) > 0.8 * day["lum"]:
                f.append(f"night_bright({r['lum']:.0f} vs day {day['lum']:.0f})")
        if l % 2 == 0 and l >= 2:
            other = key.get((n, t, w, l - 2))
            if other and "frame" in other and "frame" in r:
                a = np.asarray(Image.open(r["frame"]).convert("L"), dtype=np.int16)
                b = np.asarray(Image.open(other["frame"]).convert("L"), dtype=np.int16)
                if np.abs(a - b).mean() < 6:
                    f.append("twin(arrangements look the same)")
        if f:
            flags.append(dict(look="/".join(map(str, r["look"])), pack=r["pack"], flags=f))
    json.dump(flags, open(os.path.join(QA, "report.json"), "w"), indent=0)
    lines = [f"# Background QA\n\n{len(rows)} looks measured, {len(flags)} flagged\n"] + [f"- {x['look']}: {', '.join(x['flags'])}" for x in flags]
    open(os.path.join(QA, "report.md"), "w").write("\n".join(lines))
    # contact sheets per pack, 12 looks per sheet, red frame on flagged looks
    flagged = {x["look"] for x in flags}
    by_pack = {}
    for r in rows:
        by_pack.setdefault(r["pack"], []).append(r)
    sd = os.path.join(QA, "sheets")
    os.makedirs(sd, exist_ok=True)
    for pack, lst in by_pack.items():
        for k in range(0, len(lst), 12):
            part = lst[k:k + 12]
            sheet = Image.new("RGB", (480 * 4, 270 * 3), "white")
            dr = ImageDraw.Draw(sheet)
            for j, r in enumerate(part):
                if "frame" not in r:
                    continue
                x, y = (j % 4) * 480, (j // 4) * 270
                sheet.paste(Image.open(r["frame"]).convert("RGB").resize((480, 270)), (x, y))
                lid = "/".join(map(str, r["look"]))
                dr.rectangle([x, y, x + 300, y + 16], fill="black")
                dr.text((x + 4, y + 2), lid, fill="white")
                if lid in flagged:
                    dr.rectangle([x, y, x + 479, y + 269], outline="red", width=4)
            sheet.save(os.path.join(sd, f"{pack}_{k // 12:03d}.jpg"), quality=82)
    print(f"{len(rows)} looks, {len(flags)} flagged; sheets in {sd}")


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "plan":
        plan()
    elif c == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 2)
    elif c == "report":
        report()
    elif c == "one":
        jobs = json.load(open(os.path.join(QA, "jobs.json")))
        print(one(jobs[int(sys.argv[2])]))
