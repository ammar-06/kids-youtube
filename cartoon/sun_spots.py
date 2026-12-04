"""Find a clear patch of sky for the sun and moon in every outdoor theme arrangement.

    python cartoon/sun_spots.py            -> cartoon/sun_spots.json

Each arrangement is drawn without its sky (hills, trees, cliffs, houses, foreground) in headless Chromium at 1/5 size.
For each time of day the sun / moon goes to the spot nearest its usual place whose face is (almost) not covered.
bgkit.Ctx.sky() reads the table; positions are in the theme's own layout x, so mirrored layouts flip with it.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "sun_spots.json")
SC = 0.2
# time -> (default x, default y, face radius)
ORB = {"morning": (320, 260, 90), "day": (1640, 150, 84), "sunset": (1500, 260, 110), "night": (1560, 170, 64)}


def scene_svg(name, arr, t):
    import bgkit
    th = bgkit.THEMES[name]
    if t not in th["times"]:
        return None
    w = "clear" if "clear" in th["weathers"] else th["weathers"][0]
    k = bgkit.Ctx("ss_", t, w, arr * 2, 1, th["kind"])
    k.name = name
    k.no_table = True
    th["fn"](k)
    if not k.L["sky"]:
        return None
    body = "".join("".join(k.L[n]) for n in ("far", "mid", "ground", "props", "lights", "front"))
    return f'{bgkit.S}<defs>{"".join(k.defs)}</defs>{body}</svg>'


def cover(alpha, x, y, r):
    h, w = alpha.shape
    yy, xx = np.ogrid[:h, :w]
    m = (xx - x * SC) ** 2 + (yy - y * SC) ** 2 <= (r * 1.1 * SC) ** 2
    m &= (yy >= 0)
    inside = m.sum()
    if inside == 0:
        return 1.0
    return float((alpha[m] > 40).sum()) / float(inside)


def best(alpha, time):
    x0, y0, r = ORB[time]
    ys = [y0] + [v for v in (130, 170, 210) if v < y0]
    cands = []
    for y in ys:
        for x in range(150, 1780, 20):
            c = cover(alpha, x, y, r)
            cands.append((c, x, y))
    ok = [c for c in cands if c[0] < 0.02]
    pool = ok or sorted(cands)[:5]
    if not ok and pool[0][0] > 0.5:          # sky hidden everywhere (under the sea): keep the usual place
        return [x0, y0, round(pool[0][0], 3)]
    c, x, y = min(pool, key=lambda q: abs(q[1] - x0) / 400 + abs(q[2] - y0) / 150 + q[0] * 20)
    return [x, y, round(c, 3)]


def main():
    import library4, bgkit  # noqa: F401
    from playwright.sync_api import sync_playwright
    from PIL import Image
    import io
    table = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": int(1920 * SC), "height": int(1080 * SC)})
        for name, th in bgkit.THEMES.items():
            for arr in range(th["arrangements"]):
                row = {}
                for t in ORB:
                    svg = scene_svg(name, arr, t)
                    if svg is None:
                        continue
                    svg = svg.replace('style="position:absolute;left:0;top:0;overflow:visible"', f'style="position:absolute;left:0;top:0" width="{1920 * SC:.0f}" height="{1080 * SC:.0f}"', 1)
                    svg = svg.replace('width="1920" height="1080" viewBox', 'viewBox', 1)
                    pg.set_content(f'<html><body style="margin:0;background:transparent">{svg}</body></html>')
                    png = pg.screenshot(omit_background=True)
                    alpha = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))[..., 3]
                    row[t] = best(alpha, t)
                if not row:
                    continue
                table[f"{name}/{arr}"] = row
                moved = {t: v[:2] for t, v in table[f"{name}/{arr}"].items() if v[:2] != list(ORB[t][:2])}
                print(f"{name}/{arr}", moved or "default ok", flush=True)
        b.close()
    json.dump(table, open(OUT, "w"), indent=0)
    print(len(table), "arrangements ->", OUT)


if __name__ == "__main__":
    main()
