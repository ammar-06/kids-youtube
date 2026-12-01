"""Contact sheet of background looks: one 2-second shot per look, snapshot mid-shot, tiled 4 across.

    python cartoon/bg_preview.py <pack module> [theme ...] [--all-weather] [--out name]
    e.g. python cartoon/bg_preview.py bg_outdoor farm      -> every look of 'farm'
         python cartoon/bg_preview.py bg_outdoor            -> every theme in the pack, one look per time of day
Writes cartoon3d/bgpreview/<out>/sheet-N.jpg (12 looks per sheet) and prints the paths.
"""
import importlib, os, shutil, subprocess, sys, glob, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from story2d import Story  # noqa: E402
import bgkit  # noqa: E402


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = [a for a in sys.argv[1:] if a.startswith("--")]
    out_name = next((f.split("=", 1)[1] for f in flags if f.startswith("--out=")), "_".join(args) or "all")
    importlib.import_module(args[0])
    names = args[1:] or [n for n in bgkit.THEMES]
    items = []
    for n in names:
        th = bgkit.THEMES[n]
        if len(args) > 1:                 # one theme asked for: every look
            items += bgkit.looks(n)
        else:                              # whole pack: each time of day once, weather and layout rotating
            for i, t in enumerate(th["times"]):
                items.append((n, t, th["weathers"][i % len(th["weathers"])], i % th["layouts"]))
    SH = 2.0
    D = len(items) * SH
    sb = Story(D, "h")
    for i, (n, t, w, l) in enumerate(items):
        p = f"b{i}_"
        back, front, anim = bgkit.build(n, t, w, l, p)
        sb.shot(i * SH, i * SH + SH, back, front, trans="cut" if False else "wipe")
        anim(sb.st, i * SH - 0.6, i * SH + SH)
        sb.ui_html(f'<div class="abs lab" id="lb{i}" style="opacity:0">{bgkit.look_id(n, t, w, l)}</div>')
        sb.st.set(f"#lb{i}", {"opacity": 1}, i * SH)
        sb.st.set(f"#lb{i}", {"opacity": 0}, i * SH + SH - 0.01)
    out = os.path.join(ROOT, "cartoon3d", "bgpreview", out_name)
    shutil.rmtree(os.path.join(out, "snap"), ignore_errors=True)
    sb.write(out, "bg preview", None, ".lab{left:16px;top:12px;z-index:99;font:bold 40px sans-serif;color:#fff;background:#000a;padding:4px 16px;border-radius:10px}",
             os.path.join(ROOT, "assets", "fonts", "Fredoka.ttf"))
    at = ",".join(f"{i * SH + 1.3:.1f}" for i in range(len(items)))
    subprocess.run(f"npx --yes hyperframes@0.9.40 snapshot --at {at} --no-end -o snap --timeout 170000", cwd=out, shell=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    from PIL import Image
    fr = sorted(glob.glob(os.path.join(out, "snap", "frame-*.png")), key=lambda q: int(re.search(r"frame-(\d+)", q).group(1)))
    W, H = 480, 270
    for k in range(0, len(fr), 12):
        part = fr[k:k + 12]
        rows = (len(part) + 3) // 4
        sheet = Image.new("RGB", (W * 4, H * rows), "white")
        for j, f in enumerate(part):
            sheet.paste(Image.open(f).convert("RGB").resize((W, H)), ((j % 4) * W, (j // 4) * H))
        path = os.path.join(out, f"sheet-{k // 12}.jpg")
        sheet.save(path, quality=85)
        print(path)
    print(len(items), "looks")


if __name__ == "__main__":
    main()
