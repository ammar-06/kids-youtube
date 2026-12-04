"""Move QA: render moves on one character against a plain key colour, then measure every frame.

    python cartoon/qa_moves.py render <out> <char> <start_view> <move,move,...>      -> <out>/index.html + plan.json
    python cartoon/qa_moves.py go <out> <char> <start_view> <moves file|list>         render + video + metrics
    python cartoon/qa_moves.py sheets <out_glob> <sheet prefix>                       visual sheets (all chars per move)

Every move starts from a hard reset (all parts at rest, front view, home x), optionally turned to <start_view>.
Per frame (6 fps) the actor's silhouette is found by colour key and checked:
  detached   a second blob bigger than 1.5 % of the body (a part has come loose)
  offscreen  the body touches the frame edge
  end_pose   after the move the body is not back at its rest outline (front-ending moves)
  end_ground after the move the feet are not back on the ground
  error      the move raised an exception while building
Results: <out>/metrics.json, frames in <out>/frames/.
"""
import glob, importlib, inspect, json, math, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

KEY = (184, 240, 176)            # light green key colour, far from every character colour
FPS = 6
HEIGHT = {"mo4": 420, "zara4": 430, "mom4": 590, "dad4": 600, "grandpa4": 580, "biscuit4": 330}
GAP = 0.5                         # rest gap after each move (end frame is taken in here)


def all_moves():
    import library4
    return library4.MOVES


def reset(a, t):
    """hard reset of every animated property of the actor at time t"""
    mod = a.mod
    for v in mod.VIEWS:
        a.tw(f".vw-{v}", {"opacity": 1 if v == "front" else 0}, t, "set")
        for part in mod.PIV[v]:
            a.tw(f".vw-{v} .p-{part}", {"rotation": 0, "x": 0, "y": 0, "scaleX": 1, "scaleY": 1}, t, "set")
        for p in ("arm-r", "arm-l"):
            a.tw(f".vw-{v} .p-{p}", {"opacity": 1}, t, "set")
        a.tw(f".vw-{v} .p-brows", {"y": 0}, t, "set")
    a.tw(".p-all", {"x": 0, "y": 0, "rotation": 0, "scaleX": 1, "scaleY": 1, "skewX": 0, "scale": 1, "opacity": 1}, t, "set")
    a.tw(".flip", {"rotation": 0, "scaleX": 1}, t, "set")
    a.tw("", {"x": 0, "y": 0}, t, "set")
    a.tw(".p-lid", {"scaleY": 0.001, "transformOrigin": "50% 0%"}, t, "set")
    a.tw(".p-pupils", {"x": 0, "y": 0}, t, "set")
    a.tw(".rb-r", {"opacity": 0}, t, "set")
    a.tw(".rb-l", {"opacity": 0}, t, "set")
    a.mouth("smile", t)
    a.x = a._x0()
    a.view, a.dir = "front", 1


def move_kwargs(fn, x):
    """keep travel moves on screen: dx at most 340 px, towards the middle"""
    kw = {}
    try:
        sig = inspect.signature(fn)
    except (TypeError, ValueError):
        return kw
    for k in ("dx",):
        if k in sig.parameters:
            d = sig.parameters[k].default
            d = d if isinstance(d, (int, float)) else 300
            kw[k] = math.copysign(min(abs(d), 340), d)
    if "frm" in sig.parameters:
        kw["frm"] = -700
    return kw


def build(out, char, start, names):
    """one fresh copy of the character per move (shown only during its own window), so no move can affect the next"""
    from rig2d import Stage
    from actor4 import Actor
    import moves4
    M = all_moves()
    mod = importlib.import_module(char)
    st = Stage(10, unit_px=360, ground_y=945)
    rest = Actor(st, "rest", mod, x=960, ground=952, height=HEIGHT[char], z=20)
    st.html.append(rest.html())
    plan = {"char": char, "start": start, "rest": [0.15, 0.45], "moves": []}
    st.set("#rest", {"opacity": 0}, 0.55)
    t = 0.6
    for i, n in enumerate(names):
        a = Actor(st, f"a{i}", mod, x=960, ground=952, height=HEIGHT[char], z=20)
        st.html.append(a.html())
        st.set(f"#a{i}", {"opacity": 0}, 0)
        st.set(f"#a{i}", {"opacity": 1}, t)
        t0 = t + 0.05
        if start != "front":
            t0 = a.turn(start, 1, t0)
        rec = {"move": n, "t0": round(t0, 3)}
        try:
            fn = M[n]
            t1 = fn(a, t0, **move_kwargs(fn, a.x))
            rec["t1"] = round(max(t1, t0 + 0.2), 3)
            rec["end_view"] = a.view
            rec["travel"] = abs(a.x - a._x0()) > 5
        except Exception as e:                       # noqa: BLE001
            rec["t1"] = round(t0 + 0.2, 3)
            rec["error"] = f"{type(e).__name__}: {e}"
        plan["moves"].append(rec)
        t = rec["t1"] + GAP
        st.set(f"#a{i}", {"opacity": 0}, t - 0.02)
    st.D = t + 0.3
    css = (".actor svg{width:100%;height:100%;overflow:visible}.actor .flip{transform-origin:50% 100%}.p-shadow{display:none}"
           f"html,body,#root{{background:rgb{KEY} !important}}")
    st.write(out, "qa", extra_css=css)
    p = os.path.join(out, "index.html")
    s = open(p, encoding="utf-8").read().replace('data-fps="30"', f'data-fps="{FPS}"')
    open(p, "w", encoding="utf-8").write(s)
    json.dump(plan, open(os.path.join(out, "plan.json"), "w"), indent=0)
    return plan


def render(out):
    subprocess.run("npx --yes hyperframes@0.9.40 render -o qa.mp4", cwd=out, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    fd = os.path.join(out, "frames")
    shutil.rmtree(fd, ignore_errors=True)
    os.makedirs(fd)
    subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(out, "qa.mp4"), "-vf", "scale=960:-1", os.path.join(fd, "f%05d.png")])
    return sorted(glob.glob(os.path.join(fd, "f*.png")))


def mask_of(path):
    import numpy as np
    from PIL import Image
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
    d = np.abs(im - np.array(KEY, dtype=np.int16)).sum(axis=2)
    return d > 40


def frame_stats(m):
    import numpy as np
    from scipy import ndimage
    if m.sum() < 50:
        return dict(empty=True)
    lab, n = ndimage.label(m)
    sizes = np.bincount(lab.ravel())[1:]
    sizes.sort()
    big = int(sizes[-1])
    second = int(sizes[-2]) if len(sizes) > 1 else 0
    ys, xs = np.nonzero(m)
    h, w = m.shape
    return dict(area=int(m.sum()), big=big, second=second, low=int(ys.max()), top=int(ys.min()), left=int(xs.min()), right=int(xs.max()),
                edge=bool(xs.min() <= 1 or xs.max() >= w - 2 or ys.min() <= 1))


def measure(out):
    import numpy as np
    plan = json.load(open(os.path.join(out, "plan.json")))
    frames = sorted(glob.glob(os.path.join(out, "frames", "f*.png")))
    if not frames:
        return None
    fidx = lambda t: min(len(frames) - 1, max(0, int(round(t * FPS))))
    rest_m = mask_of(frames[fidx(0.3)])
    rest = frame_stats(rest_m)
    res = {"char": plan["char"], "start": plan["start"], "moves": []}
    for rec in plan["moves"]:
        flags = []
        if "error" in rec:
            flags.append("error: " + rec["error"])
        idx = list(range(fidx(rec["t0"]), fidx(rec["t1"]) + 1))
        worst_second = 0
        for i in idx:
            s = frame_stats(mask_of(frames[i]))
            if s.get("empty"):
                continue
            if s["second"] > 0.015 * s["big"]:
                worst_second = max(worst_second, s["second"] / s["big"])
            if s["edge"] and not rec.get("travel"):
                flags.append(f"offscreen@{i / FPS:.2f}")
        if worst_second:
            flags.append(f"detached({worst_second:.3f})")
        e = fidx(rec["t1"] + 0.3)
        em = mask_of(frames[e])
        es = frame_stats(em)
        if not es.get("empty") and abs(es["low"] - rest["low"]) > 6:
            flags.append(f"end_ground({es['low'] - rest['low']:+d}px)")
        if not rec.get("travel") and rec.get("end_view") == "front" and plan["start"] == "front" and not es.get("empty"):
            inter = np.logical_and(em, rest_m).sum()
            uni = np.logical_or(em, rest_m).sum()
            iou = inter / max(1, uni)
            if iou < 0.92:
                flags.append(f"end_pose(iou {iou:.2f})")
        res["moves"].append(dict(move=rec["move"], t0=rec["t0"], t1=rec["t1"], flags=sorted(set(f for f in flags if not f.startswith("offscreen"))) +
                                 ([f for f in flags if f.startswith("offscreen")][:1])))
    json.dump(res, open(os.path.join(out, "metrics.json"), "w"), indent=0)
    return res


def sheets(outs, prefix, per=3, cols=4, only=None):
    """one image per `per` moves: rows = characters, columns = frames (25/50/75 % + end); moves side by side"""
    from PIL import Image, ImageDraw
    runs = []
    for o in outs:
        if os.path.exists(os.path.join(o, "metrics.json")):
            runs.append((o, json.load(open(os.path.join(o, "metrics.json")))))
    names = [m["move"] for m in runs[0][1]["moves"]] if runs else []
    if only:
        names = [n for n in names if n in only]
    CW, CH = 170, 190
    written = []
    for k in range(0, len(names), per):
        group = names[k:k + per]
        sheet = Image.new("RGB", (CW * cols * len(group) + 10 * (len(group) - 1), CH * len(runs) + 22), "white")
        dr = ImageDraw.Draw(sheet)
        for gi, n in enumerate(group):
            ox = gi * (CW * cols + 10)
            dr.text((ox + 4, 4), n, fill="black")
            for ri, (o, res) in enumerate(runs):
                frames = sorted(glob.glob(os.path.join(o, "frames", "f*.png")))
                rec = next((m for m in res["moves"] if m["move"] == n), None)
                if not rec or not frames:
                    continue
                import numpy as np
                rm = mask_of(frames[min(len(frames) - 1, int(round(0.3 * FPS)))])     # the rest pose sets one fixed scale per row
                rys, _ = np.nonzero(rm)
                rest_h = (rys.max() - rys.min()) if len(rys) else 300
                rest_cy = (rys.max() + rys.min()) / 2 if len(rys) else 270      # rows stay anchored to the floor, so jumps show as height
                ts = [rec["t0"] + (rec["t1"] - rec["t0"]) * f for f in (0.25, 0.5, 0.75)] + [rec["t1"] + 0.3]
                for ci, tt in enumerate(ts):
                    im = Image.open(frames[min(len(frames) - 1, int(round(tt * FPS)))]).convert("RGB")
                    w, h = im.size
                    m = mask_of(frames[min(len(frames) - 1, int(round(tt * FPS)))])
                    import numpy as np
                    ys, xs = np.nonzero(m)
                    if len(xs):
                        bh = max(rest_h * 1.6, (ys.max() - ys.min()) * 1.1)      # never zoom in past the rest size; room above for jumps
                        bw = bh * CW / CH
                        cxp, cyp = (xs.min() + xs.max()) / 2, rest_cy - rest_h * 0.2
                        box = (int(cxp - bw / 2), int(cyp - bh / 2), int(cxp + bw / 2), int(cyp + bh / 2))
                    else:
                        box = (w // 2 - 130, int(h * 0.18), w // 2 + 130, int(h * 0.98))
                    tile = Image.new("RGB", (box[2] - box[0], box[3] - box[1]), KEY)       # crop past the frame edge shows key colour, not black
                    tile.paste(im, (-box[0], -box[1]))
                    sheet.paste(tile.resize((CW, CH)), (ox + ci * CW, 22 + ri * CH))
                if rec["flags"]:
                    dr.rectangle([ox, 22 + ri * CH, ox + CW * cols - 1, 22 + ri * CH + CH - 1], outline="red", width=3)
        p = f"{prefix}{k // per:03d}.jpg"
        sheet.save(p, quality=82)
        written.append(p)
    return written


def resolve_names(spec):
    M = all_moves()
    if spec.startswith("file:"):
        mod = spec[5:]
        importlib.import_module(mod)
        import moves4
        names = [k for k, f in M.items() if getattr(f, "__module__", "") == mod]
        if mod == "moves4_steps":
            names = [k for k in M if k.startswith("step:")] if "steps" in spec else names
        return names
    if spec.startswith("@"):
        return open(spec[1:]).read().strip().split(",")
    return spec.split(",")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd in ("render", "go"):
        out, char, start, spec = sys.argv[2:6]
        names = resolve_names(spec)
        build(out, char, start, names)
        if cmd == "go":
            render(out)
            r = measure(out)
            bad = [m for m in r["moves"] if m["flags"]]
            print(f"{char} {start}: {len(r['moves'])} moves, {len(bad)} flagged")
            for m in bad:
                print("  ", m["move"], m["flags"])
    elif cmd == "measure":
        print(json.dumps(measure(sys.argv[2])["moves"][:3]))
    elif cmd == "sheets":
        outs = sorted(glob.glob(sys.argv[2]))
        only = set(json.load(open(sys.argv[4]))) if len(sys.argv) > 4 else None     # optional json list of move names
        print("\n".join(sheets(outs, sys.argv[3], only=only)))
