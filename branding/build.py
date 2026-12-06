"""Moosicland channel art: logo (800x800 profile picture), banner (2560x1440), wordmark (transparent PNG).

    python branding/build.py            -> branding/out/logo_800.png, logo_1080.png, banner_2560x1440.png, wordmark.png

Built like the video thumbnails (same rig, backgrounds and lettering), rendered with hyperframes snapshot.
"""
import importlib, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "cartoon"))
import story4  # noqa: E402  (registers bgkit themes, CHARS, MOVES)
import bgkit  # noqa: E402
from rig2d import Stage  # noqa: E402
from actor4 import Actor  # noqa: E402
from PIL import Image  # noqa: E402

OUT = os.path.join(HERE, "out")
WORK = os.path.join(ROOT, "cartoon3d", "branding")
HF = story4.HF
RAIN = story4.RAIN
INK = "#5b4636"


def cow(size, x, y, z=50, sing=True):
    """the Moosicland cow: front-facing, headphones on, singing. size = rendered width in px (viewBox 400x420)"""
    mouth = ('<path d="M166 270 Q200 336 234 270 Q200 286 166 270Z" fill="#8a2240" stroke="%s" stroke-width="4" stroke-linejoin="round"/>'
             '<path d="M182 300 Q200 318 218 300 Q200 292 182 300Z" fill="#ff6f8e"/>' % INK) if sing else \
            f'<path d="M172 276 Q200 300 228 276" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
    svg = f'''<svg viewBox="0 0 400 420" width="{size}" height="{size * 1.05:.0f}" style="overflow:visible">
<defs>
 <radialGradient id="cwHead" cx=".42" cy=".32" r=".8"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#efe3d6"/></radialGradient>
 <linearGradient id="cwMuz" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd3dc"/><stop offset="1" stop-color="#ff9cb2"/></linearGradient>
 <linearGradient id="cwCup" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff7a3d"/><stop offset="1" stop-color="#ff4d1f"/></linearGradient>
</defs>
<path d="M78 196 C 66 -46, 334 -46, 322 196" fill="none" stroke="{INK}" stroke-width="30" stroke-linecap="round"/>
<path d="M78 196 C 66 -46, 334 -46, 322 196" fill="none" stroke="#ff5a1f" stroke-width="20" stroke-linecap="round"/>
<path d="M96 120 C 104 20, 296 20, 304 120" fill="none" stroke="#ffb08a" stroke-width="5" stroke-linecap="round" opacity=".8"/>
<g transform="rotate(-28 64 150)"><ellipse cx="64" cy="150" rx="54" ry="27" fill="url(#cwHead)" stroke="{INK}" stroke-width="5"/>
 <ellipse cx="58" cy="150" rx="34" ry="14" fill="#ffb3c4"/></g>
<g transform="rotate(28 336 150)"><ellipse cx="336" cy="150" rx="54" ry="27" fill="url(#cwHead)" stroke="{INK}" stroke-width="5"/>
 <ellipse cx="342" cy="150" rx="34" ry="14" fill="#ffb3c4"/></g>
<path d="M140 92 C 120 66, 118 40, 132 24 C 146 48, 160 64, 172 78 Z" fill="#ffe7a3" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>
<path d="M260 92 C 280 66, 282 40, 268 24 C 254 48, 240 64, 228 78 Z" fill="#ffe7a3" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>
<ellipse cx="200" cy="190" rx="128" ry="118" fill="url(#cwHead)" stroke="{INK}" stroke-width="6"/>
<path d="M112 124 C 100 96, 140 74, 164 92 C 184 108, 170 142, 142 144 C 124 146, 116 136, 112 124Z" fill="#7a5240"/>
<path d="M262 138 C 288 116, 324 140, 318 172 C 312 198, 274 196, 260 178 C 250 164, 250 150, 262 138Z" fill="#7a5240"/>
<path d="M186 76 C 178 58, 196 50, 200 62 C 204 48, 224 56, 214 76" fill="#7a5240" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
<path d="M132 140 Q 152 126 172 138" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>
<path d="M228 138 Q 248 126 268 140" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>
<ellipse cx="154" cy="180" rx="23" ry="28" fill="#2b2230"/><ellipse cx="246" cy="180" rx="23" ry="28" fill="#2b2230"/>
<circle cx="162" cy="169" r="9" fill="#fff"/><circle cx="254" cy="169" r="9" fill="#fff"/>
<circle cx="147" cy="192" r="4.5" fill="#fff"/><circle cx="239" cy="192" r="4.5" fill="#fff"/>
<ellipse cx="112" cy="226" rx="20" ry="12" fill="#ff8fa8" opacity=".6"/><ellipse cx="288" cy="226" rx="20" ry="12" fill="#ff8fa8" opacity=".6"/>
<ellipse cx="200" cy="262" rx="102" ry="66" fill="url(#cwMuz)" stroke="{INK}" stroke-width="5"/>
<ellipse cx="166" cy="244" rx="12" ry="8" fill="#d6607a"/><ellipse cx="234" cy="244" rx="12" ry="8" fill="#d6607a"/>
{mouth}
<rect x="48" y="176" width="52" height="92" rx="24" fill="url(#cwCup)" stroke="{INK}" stroke-width="5"/>
<rect x="300" y="176" width="52" height="92" rx="24" fill="url(#cwCup)" stroke="{INK}" stroke-width="5"/>
<rect x="60" y="190" width="14" height="56" rx="7" fill="#ffb08a" opacity=".8"/><rect x="312" y="190" width="14" height="56" rx="7" fill="#ffb08a" opacity=".8"/>
</svg>'''
    return f'<div class="abs" style="left:{x - size / 2:.0f}px;top:{y:.0f}px;z-index:{z}">{svg}</div>'


def note(x, y, size, col, rot=0, double=False, z=40):
    if double:
        body = (f'<path d="M18 70 L18 14 L62 4 L62 60" fill="none" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>'
                f'<path d="M18 70 L18 14 L62 4 L62 60" fill="none" stroke="{col}" stroke-width="6" stroke-linejoin="round"/>'
                f'<ellipse cx="10" cy="72" rx="14" ry="11" fill="{col}" stroke="{INK}" stroke-width="4"/>'
                f'<ellipse cx="54" cy="62" rx="14" ry="11" fill="{col}" stroke="{INK}" stroke-width="4"/>')
    else:
        body = (f'<path d="M30 72 L30 8 Q 44 22 60 26" fill="none" stroke="{INK}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="M30 72 L30 8 Q 44 22 60 26" fill="none" stroke="{col}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<ellipse cx="20" cy="74" rx="16" ry="12" fill="{col}" stroke="{INK}" stroke-width="4"/>')
    return (f'<div class="abs" style="left:{x}px;top:{y}px;z-index:{z};transform:rotate({rot}deg)">'
            f'<svg viewBox="-6 -4 80 92" width="{size}" height="{size * 1.15:.0f}" style="overflow:visible">{body}</svg></div>')


def wordmark(text, size, x, y, w, z=80, rot=-2, stroke=None):
    stroke = stroke or round(size * 0.11)
    letters, j = "", 0
    for ch in text:
        letters += f'<span style="-webkit-text-stroke-color:{RAIN[j % 6]}">{ch}</span>'
        j += 1
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;text-align:center;z-index:{z};font-family:Rounded,sans-serif;'
            f'font-size:{size}px;font-weight:700;line-height:1;color:#fff;-webkit-text-stroke:{stroke}px #ff5a1f;paint-order:stroke fill;'
            f'text-shadow:0 {round(size * 0.08)}px 0 rgba(0,0,0,.22);transform:rotate({rot}deg);white-space:nowrap">{letters}</div>')


def tagline(text, size, x, y, w, z=80):
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;text-align:center;z-index:{z};font-family:Rounded,sans-serif;'
            f'font-size:{size}px;font-weight:700;color:#fff;-webkit-text-stroke:{round(size * 0.22)}px #1f6fd6;paint-order:stroke fill;white-space:nowrap">{text}</div>')


def render(name, build, region, scale, dst_size=None, transparent=False):
    st = Stage(2.0, unit_px=430, ground_y=1010)
    build(st)
    out = os.path.join(WORK, name)
    shutil.rmtree(out, ignore_errors=True)
    css = ".actor svg{width:100%;height:100%;overflow:visible}.actor .flip{transform-origin:50% 100%}"
    if transparent:
        css += "html,body,#root{background:transparent!important}"
    st.write(out, name, extra_css=css, fonts_from=story4.FONT)
    snap = os.path.join(out, "snap")
    rc = subprocess.run(f'{HF} snapshot --at 0.9 --no-end -o snap --zoom "{region}" --zoom-scale {scale} --timeout 120000',
                        cwd=out, shell=True, capture_output=True, text=True)
    pngs = sorted(f for f in os.listdir(snap) if f.endswith(".png") and f.startswith("frame")) if os.path.isdir(snap) else []
    if rc.returncode or not pngs:
        print(rc.stdout[-1500:], rc.stderr[-1500:])
        raise SystemExit(f"snapshot failed for {name}")
    im = Image.open(os.path.join(snap, pngs[0]))
    if dst_size:
        im = im.resize(dst_size, Image.LANCZOS)
    return im


# ----------------------------------------------------------------------------------------------- logo
def build_logo(st):
    # the square 420..1500 x 0..1080 is the logo; YouTube shows it as a circle
    st.html.append('<div class="abs" style="left:420px;top:0;width:1080px;height:1080px;'
                   'background:radial-gradient(circle at 50% 42%, #fff6b8 0%, #ffd84d 38%, #ffb21f 70%, #ff8a00 100%)"></div>')
    rays = "".join(f'<div class="abs" style="left:960px;top:470px;width:900px;height:90px;transform-origin:0 50%;'
                   f'transform:rotate({k * 30}deg);background:linear-gradient(90deg, rgba(255,255,255,.38), rgba(255,255,255,0));'
                   f'clip-path:polygon(0 50%, 100% 0, 100% 100%)"></div>' for k in range(12))
    st.html.append(f'<div class="abs" style="left:420px;top:0;width:1080px;height:1080px;overflow:hidden">'
                   f'<div class="abs" style="left:-420px;top:0;width:1920px;height:1080px">{rays}</div></div>')
    st.html.append('<div class="abs" style="left:420px;top:720px;width:1080px;height:320px;'
                   'background:radial-gradient(ellipse at 50% 0%, #7fd65a 0%, #4cb83a 60%, #3a9e2e 100%);border-radius:50% 50% 0 0 / 30% 30% 0 0"></div>')
    st.html.append(cow(660, 960, 40, z=50))
    for x, y, s, c, r, d in ((610, 190, 90, RAIN[4], -14, False), (1220, 160, 96, RAIN[5], 12, True),
                             (560, 470, 78, RAIN[3], -8, True), (1290, 480, 80, RAIN[0], 10, False)):
        st.html.append(note(x, y, s, c, r, d))
    st.ui.append(wordmark("Moosicland", 150, 420, 740, 1080, rot=-3))


# --------------------------------------------------------------------------------------------- banner
def build_banner(st):
    # mobile-safe strip (2560x1440 -> 1546x423 centre) is x 380..1540, y 381..698 in this 1920x1080 frame
    back, front, anim = bgkit.build("farm", "day", "clear", 0, "bn_", seed=11)
    st.html.append('<div class="abs" style="inset:0;background:linear-gradient(#4fb4ff,#9fd8ff)"></div>')
    st.html.append('<div class="abs" style="left:0;top:820px;width:1920px;height:260px;background:#5cbf45"></div>')
    st.html.append(f'<div class="abs" style="inset:0;transform:translateY(-250px)">{back}</div>')
    st.html.append(f'<div class="abs" style="inset:0;transform:translateY(-250px);z-index:60">{front}</div>')
    ground = 700
    cast = (("dad", 110, "cheer"), ("mom", 225, "wave"), ("zara", 320, "cheer"),
            ("mo", 1625, "cheer"), ("biscuit", 1730, None), ("grandpa", 1840, "wave"))
    for zi, (n, x, mv_) in enumerate(cast):
        modname, h = story4.CHARS[n]
        a = Actor(st, f"b{n}", importlib.import_module(modname), x=x, ground=ground, height=h * 0.56, z=20 + zi)
        a.name, a.busy = n, []
        st.html.append(a.html())
        if mv_:
            try:
                story4.MOVES[mv_](a, 0.05)
            except Exception as e:  # noqa: BLE001
                print("banner move skipped", n, mv_, e)
        a.mouth("wide" if n != "biscuit" else "open", 0.0)
    st.html.append(cow(310, 565, 372, z=70))
    for x, y, s, c, r, d in ((415, 392, 52, RAIN[4], -14, False), (700, 384, 56, RAIN[5], 12, True)):
        st.html.append(note(x, y, s, c, r, d, z=72))
    st.ui.append(wordmark("Moosicland", 128, 730, 420, 810, rot=-3))
    st.ui.append(tagline("Fast, fun sing-along songs!", 46, 730, 590, 810))


def build_wordmark(st):
    st.ui.append(wordmark("Moosicland", 190, 160, 420, 1600, rot=-3))


def build_badge(st):
    """the corner watermark for the videos: cow head over the name, transparent background"""
    st.html.append(cow(520, 960, 170, z=50))
    st.ui.append(wordmark("Moosicland", 150, 560, 575, 800, rot=-3))


def make_badge():
    from PIL import ImageFilter
    bd = render("badge", build_badge, "560,150,800,610", 0.75, transparent=True)
    bd = bd.crop(bd.getbbox())
    pad = 24                                            # soft drop shadow so it reads on any background
    out = Image.new("RGBA", (bd.width + 2 * pad, bd.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (40, 25, 20, 0))
    sh.putalpha(Image.new("L", out.size, 0))
    a = Image.new("L", out.size, 0)
    a.paste(bd.split()[-1], (pad, pad + 8))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.45)))
    out.alpha_composite(sh)
    out.alpha_composite(bd, (pad, pad))
    out.save(os.path.join(OUT, "badge.png"))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1:] == ["badge"]:
        make_badge()
        return
    big = render("logo", build_logo, "420,0,1080,1080", 1)
    big.convert("RGB").save(os.path.join(OUT, "logo_1080.png"))
    big.convert("RGB").resize((800, 800), Image.LANCZOS).save(os.path.join(OUT, "logo_800.png"))
    ban = render("banner", build_banner, "0,0,1920,1080", 1.3334, dst_size=(2560, 1440))
    ban.convert("RGB").save(os.path.join(OUT, "banner_2560x1440.png"))
    wm = render("wordmark", build_wordmark, "120,330,1680,420", 1.5, transparent=True)
    wm.save(os.path.join(OUT, "wordmark.png"))
    make_badge()
    print("done:", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
