"""YouTube thumbnails (1280x720 jpg) for the family songs.

    python cartoon/thumbs.py colors | nose | count | rain
"""
import os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from rig2d import Stage  # noqa: E402
import scene2d, scenes_more  # noqa: E402
import colors_all_around as caa  # noqa: E402

FONT = os.path.join(ROOT, "assets", "fonts", "Fredoka.ttf")
RAINBOW = ["#ff3b3b", "#ff8a00", "#ffbf00", "#2fb84a", "#1f8fff", "#a259ff"]


def title_html(text, top=40, size=190, stroke="#ff5a1f", rainbow=False):
    if rainbow:
        letters, j = "", 0
        for ch in text:
            if ch == " ":
                letters += "&nbsp;"
            else:
                letters += f'<span style="-webkit-text-stroke-color:{RAINBOW[j % 6]}">{ch}</span>'
                j += 1
        text = letters
    return (f'<div class="abs" style="left:0;top:{top}px;width:1920px;text-align:center;z-index:80;font-family:Rounded,sans-serif;font-size:{size}px;'
            f'font-weight:700;color:#fff;-webkit-text-stroke:16px {stroke};paint-order:stroke fill;text-shadow:0 16px 0 rgba(0,0,0,.2);transform:rotate(-2deg)">{text}</div>')


def tag(text, x, y, bg, rot):
    return (f'<div class="abs" style="left:{x}px;top:{y}px;z-index:80;font-family:Rounded,sans-serif;font-size:70px;font-weight:700;color:#fff;'
            f'padding:6px 34px;border-radius:50px;background:{bg};box-shadow:0 8px 0 rgba(0,0,0,.15);transform:rotate({rot}deg)">{text}</div>')


def make(kind):
    st = Stage(2.0, unit_px=430, ground_y=1010)
    if kind == "colors":
        scene2d.add_to(st)
        pos = {"mo": 330, "zara": 610, "mom": 880, "dad": 1160, "grandpa": 1440, "biscuit": 1700}
    else:
        scenes_more.add_to(st, {"nose": "playroom", "count": "park", "rain": "rain"}[kind])
        pos = {"nose": {"grandpa": 300, "mo": 560, "biscuit": 780, "zara": 1080, "mom": 1360, "dad": 1640},
               "count": {"dad": 300, "zara": 560, "biscuit": 780, "mo": 1080, "mom": 1360, "grandpa": 1640},
               "rain": {"mom": 300, "biscuit": 560, "zara": 790, "mo": 1060, "dad": 1360, "grandpa": 1640}}[kind]
    for n, x in pos.items():
        st.add(n, x, z=20 if n in ("mo", "zara", "biscuit") else 10)
    for n in pos:
        st.mouth(n, "wide", 0)
    ui = []
    if kind == "colors":
        for n, (side, ang) in {"mo": ("r", -150), "zara": ("l", -30), "mom": ("r", -115), "dad": ("l", -65), "grandpa": ("l", -60)}.items():
            st.point(n, side, 0, ang, 5, 0.01)
        for pk, x, y, sz in (("red", 190, 440, 230), ("blue", 470, 400, 190), ("purple", 1690, 430, 230), ("green", 1835, 640, 170)):
            ui.append(f'<div class="abs" style="left:{x - sz / 2}px;top:{y - sz / 2}px;width:{sz}px;height:{sz}px;z-index:70">{caa.prop_svg(pk)}</div>')
        ui.append(title_html("Colors All Around!", rainbow=True, stroke="#ff6a00"))
    elif kind == "nose":
        ui.append(title_html("Touch Your Nose!", stroke="#ff3b8a"))
        ui.append(tag("NOSE!", 90, 300, "#ff3b3b", -8) + tag("TOES!", 1560, 290, "#1f8fff", 7))
    elif kind == "count":
        ui.append(title_html("Count With Me!", stroke="#ff8a00"))
        for k in range(5):
            ui.append(f'<div class="abs" style="left:{300 + k * 290}px;top:300px;width:150px;height:150px;border-radius:50%;background:{RAINBOW[k]};z-index:80;'
                      f'font-family:Rounded,sans-serif;font-weight:700;font-size:110px;color:#fff;text-align:center;line-height:150px;box-shadow:0 8px 0 rgba(0,0,0,.15)">{k + 1}</div>')
    elif kind == "rain":
        st.set("#greysky", {"opacity": 0.35}, 0)
        st.set("#rainbow", {"opacity": 1}, 0)
        ui.append(title_html("Pitter Patter Rain!", stroke="#1f8fff"))
    for u in ui:
        st.overlay(u, ui=True)
    out = os.path.join(ROOT, "cartoon3d", f"thumb_{kind}")
    st.write(out, f"{kind} thumbnail", fonts_from=FONT, extra_css=".prop svg,.abs svg{width:100%;height:100%;overflow:visible}")
    subprocess.run("npx --yes hyperframes@0.9.40 snapshot --at 1 --no-end -o snap", cwd=out, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    png = os.path.join(out, "snap", "frame-00-at-1s.png")
    dst = os.path.join(out, "thumbnail.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", png, "-vf", "scale=1280:720", "-q:v", "2", dst], check=True)
    print(dst)
    return dst


if __name__ == "__main__":
    make(sys.argv[1])
