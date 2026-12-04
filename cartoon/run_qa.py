"""Run the move QA over the whole library in parallel and collect a report.

    python cartoon/run_qa.py plan            -> cartoon3d/qa/jobs.json (chunks x characters x start views)
    python cartoon/run_qa.py run [workers]   -> runs every job not done yet (resumable)
    python cartoon/run_qa.py report          -> cartoon3d/qa/report.json + report.md (every flagged move)
"""
import concurrent.futures as cf, glob, json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
QA = os.path.join(ROOT, "cartoon3d", "qa")
CHARS = ("mo4", "zara4", "mom4", "dad4", "grandpa4", "biscuit4")
CHUNK = 45


def plan():
    import library4
    names = [k for k in library4.MOVES if not k.startswith(("pair_", "ring_around"))]
    named = [k for k in names if not k.startswith("step:")]
    steps = [k for k in names if k.startswith("step:")]
    jobs = []
    for label, lst in (("n", named), ("s", steps)):
        for i in range(0, len(lst), CHUNK):
            part = lst[i:i + CHUNK]
            lf = os.path.join(QA, "lists", f"{label}{i // CHUNK:02d}.txt")
            os.makedirs(os.path.dirname(lf), exist_ok=True)
            open(lf, "w").write(",".join(part))
            for c in CHARS:
                jobs.append(dict(out=os.path.join(QA, f"{c}_front_{label}{i // CHUNK:02d}"), char=c, start="front", list=lf))
            if label == "n":           # every hand-made move also from the other three starting views
                for sv in ("3q", "side", "back"):
                    jobs.append(dict(out=os.path.join(QA, f"mo4_{sv}_{label}{i // CHUNK:02d}"), char="mo4", start=sv, list=lf))
    json.dump(jobs, open(os.path.join(QA, "jobs.json"), "w"), indent=0)
    print(len(jobs), "jobs,", len(named), "named moves,", len(steps), "dance steps")


def one(job):
    if os.path.exists(os.path.join(job["out"], "metrics.json")):
        return job["out"], "skip"
    t = time.time()
    r = subprocess.run([sys.executable, os.path.join(HERE, "qa_moves.py"), "go", job["out"], job["char"], job["start"], "@" + job["list"]],
                       capture_output=True, text=True)
    ok = os.path.exists(os.path.join(job["out"], "metrics.json"))
    return job["out"], f"{'ok' if ok else 'FAIL'} {time.time() - t:.0f}s" + ("" if ok else " " + r.stderr[-300:])


def run(workers=4):
    jobs = json.load(open(os.path.join(QA, "jobs.json")))
    done = 0
    with cf.ThreadPoolExecutor(workers) as ex:
        for out, st in ex.map(one, jobs):
            done += 1
            print(f"[{done}/{len(jobs)}] {os.path.basename(out)} {st}", flush=True)


def report():
    rows = []
    for mf in sorted(glob.glob(os.path.join(QA, "*_*_*", "metrics.json"))):
        r = json.load(open(mf))
        for m in r["moves"]:
            if m["flags"]:
                rows.append(dict(move=m["move"], char=r["char"], start=r["start"], flags=m["flags"], run=os.path.basename(os.path.dirname(mf))))
    by_move = {}
    for x in rows:
        by_move.setdefault(x["move"], []).append(x)
    json.dump(dict(flagged=rows), open(os.path.join(QA, "report.json"), "w"), indent=0)
    lines = [f"# Move QA report\n\n{len(by_move)} moves flagged ({len(rows)} move/character/view cases)\n"]
    for mv, lst in sorted(by_move.items(), key=lambda kv: -len(kv[1])):
        lines.append(f"- {mv}: " + "; ".join(f"{x['char']}/{x['start']} {','.join(x['flags'])}" for x in lst))
    open(os.path.join(QA, "report.md"), "w").write("\n".join(lines))
    n_runs = len(glob.glob(os.path.join(QA, "*_*_*", "metrics.json")))
    print(f"{n_runs} runs measured, {len(by_move)} moves flagged, {len(rows)} cases")


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "plan":
        plan()
    elif c == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 4)
    elif c == "report":
        report()
