"""Mom in the soft style, four rigged views (reference: character/mom-turnaround.jpg). Same rig as mo4.py plus p-braid.
viewBox 0 0 400 900, soles at y=892. 3q and side face screen-right. Her braid hangs over her left shoulder.
"""
import math
from fig4 import Kit

PAL = dict(SKIN="#d49a70", SKIN_D="#b0744c", SKIN_L="#ecbd96", SKINF="#bf855c", SKINF_D="#9c6440")
GRADS = {
    "skin": ("#ecbd96", "#d49a70", "#b0744c"), "skinf": ("#d6a27c", "#bf855c", "#9c6440"),
    "hair": ("#3a3440", "#141118", "#060508"), "iris": ("#9a5e34", "#6a3a1c", "#2c160a"),
    "sclera": ("#ffffff", "#fbfaf9", "#e3dfdc"), "teal": ("#5fbab4", "#3f9a96", "#2c7a76"), "tealf": ("#52a8a2", "#358a86", "#226662"),
    "white": ("#ffffff", "#f3f1ee", "#d6d2cc"), "whitef": ("#eeebe7", "#dedad4", "#c4bfb8"),
    "shoe": ("#fff0a0", "#f2cf5a", "#c9a12e"), "shoef": ("#eedc8a", "#dcbc48", "#b08a20"),
}
K = Kit("mm4", PAL, GRADS)
G = K.G
TEAL_D = "#2c7a76"
VB_H, SOLE = 900, 892


def blossom(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})">' + "".join(
        f'<circle cx="{4.5 * math.cos(a):.1f}" cy="{4.5 * math.sin(a):.1f}" r="3.4" fill="#fbf6e8"/>' for a in (0, 1.26, 2.51, 3.77, 5.03))
        + '<circle r="2.2" fill="#f2c23a"/></g>')


def braid_svg(x, y0, n=6, step=34, lean=-2):
    out = ""
    for i in range(n):
        cx = x + lean * i
        out += f'<ellipse cx="{cx}" cy="{y0 + i * step}" rx="{21 - i * 0.6:.1f}" ry="23" fill="{G("hair")}"/>'
        out += f'<path d="M{cx - 14} {y0 + i * step - 8} Q{cx} {y0 + i * step + 8} {cx + 14} {y0 + i * step - 8}" fill="none" stroke="#3a3440" stroke-width="3" opacity="0.6"/>'
    yb = y0 + n * step - 14
    xb = x + lean * n
    return (out + f'<rect x="{xb - 16}" y="{yb}" width="32" height="9" rx="4" fill="#f2c23a"/>'
            f'<path d="M{xb - 12} {yb + 9} Q{xb - 8} {yb + 44} {xb} {yb + 52} Q{xb + 8} {yb + 44} {xb + 12} {yb + 9}z" fill="{G("hair")}"/>')


def shoe_front(x, toe=0, far=False):
    g = "shoef" if far else "shoe"
    return (f'<path d="M{x - 28 + toe} 890 Q{x - 30 + toe} 866 {x + toe} 864 Q{x + 30 + toe} 866 {x + 28 + toe} 890z" fill="{G(g)}"/>'
            f'<rect x="{x - 29 + toe}" y="885" width="58" height="7" rx="3.5" fill="#c9a12e"/>')


def leg_front(side, x, toe=0, far=False):
    tr = G("whitef" if far else "white")
    sk = G("skinf" if far else "skin")
    return (f'<g class="p-leg-{side}"><rect x="{x - 21}" y="844" width="42" height="30" rx="12" fill="{sk}"/>'
            f'<path d="M{x - 32} 610 L{x + 32} 610 L{x + 30} 848 Q{x} 860 {x - 30} 848z" fill="{tr}"/>'
            f'<path d="M{x - 28} 836 Q{x} 848 {x + 28} 836 L{x + 28} 848 Q{x} 860 {x - 28} 848z" fill="#d6d2cc" opacity="0.7"/>'
            + ("" if far else f'<path d="M{x - 6} 640 L{x - 4} 830" stroke="#e2ddd6" stroke-width="3" opacity="0.8"/>')
            + f'{shoe_front(x, toe, far)}</g>')


def kurta(dx=0, grad="teal", flowers=True):
    a = lambda v: v + dx
    path = (f"M{a(140)} 300 Q{a(200)} 290 {a(260)} 300 Q{a(290)} 310 {a(294)} 340 L{a(288)} 420 Q{a(300)} 520 {a(304)} 640 "
            f"Q{a(200)} 656 {a(96)} 640 Q{a(100)} 520 {a(112)} 420 L{a(106)} 340 Q{a(110)} 310 {a(140)} 300z")
    out = (f'<path d="{path}" fill="{G(grad)}"/>'
           f'<path d="M{a(104)} 600 L{a(106)} 642 M{a(296)} 600 L{a(294)} 642" stroke="{TEAL_D}" stroke-width="3"/>')
    if flowers:
        out += (f'<path d="M{a(184)} 298 L{a(200)} 322 L{a(216)} 298" fill="none" stroke="{TEAL_D}" stroke-width="4"/>'
                + blossom(a(172), 312) + blossom(a(200), 334, 1.2) + blossom(a(228), 312))
    return out


# ================================================================================================ FRONT
def front():
    hair_back = '<path d="M102 160 Q98 38 200 32 Q302 38 298 160 Q300 224 268 244 L132 244 Q100 224 102 160z" fill="url(#mm4-hair)"/>'
    ears = "".join(f'<ellipse cx="{x}" cy="168" rx="17" ry="24" fill="{G("skin")}"/>' for x in (112, 288))
    face = f'<ellipse cx="200" cy="150" rx="92" ry="104" fill="{G("skin")}"/>'
    cheeks = '<ellipse cx="146" cy="206" rx="22" ry="15" fill="url(#mm4-blush)"/><ellipse cx="254" cy="206" rx="22" ry="15" fill="url(#mm4-blush)"/>'
    brows = ('<g class="p-brows"><path d="M142 128 Q164 114 184 122" fill="none" stroke="#2a1c18" stroke-width="5" stroke-linecap="round"/>'
             '<path d="M216 122 Q236 114 258 128" fill="none" stroke="#2a1c18" stroke-width="5" stroke-linecap="round"/></g>')
    nose = (f'<ellipse cx="200" cy="192" rx="11" ry="9" fill="{PAL["SKIN_D"]}" opacity="0.4"/><ellipse cx="197" cy="188" rx="7" ry="5" fill="{PAL["SKIN_L"]}" opacity="0.7"/>')
    hair_front = ('<path d="M108 150 Q110 44 200 40 Q290 44 292 150 Q276 96 232 84 Q206 80 196 60 Q170 92 130 106 Q112 120 108 150z" fill="url(#mm4-hair)"/>'
                  '<path d="M196 50 Q228 70 262 100" fill="none" stroke="#4a4452" stroke-width="4" stroke-linecap="round" opacity="0.5"/>')
    head = (f'<g class="p-head">{hair_back}{ears}{face}{cheeks}{K.eye(164, 158, 22, 24, 18, lash=False)}{K.eye(236, 158, 22, 24, 18)}'
            f'{brows}{nose}{K.mouths(200, 218, 0.6, "#b04a50")}{hair_front}</g>')
    braid = f'<g class="p-braid">{braid_svg(270, 290)}</g>'
    body = f'<g class="p-body"><rect x="182" y="240" width="36" height="66" rx="12" fill="{PAL["SKIN_D"]}"/>{kurta()}</g>'
    a_r = K.arm("r", (116, 318), (82, 450), (54, 556), K.sleeve_front(116, 318, -1, "teal", TEAL_D, 0.95), K.hand_front(54, 556, -1, PAL["SKIN"], PAL["SKIN_D"], 1.05), w1=30, w2=28)
    a_l = K.arm("l", (284, 318), (318, 450), (346, 556), K.sleeve_front(284, 318, 1, "teal", TEAL_D, 0.95), K.hand_front(346, 556, 1, PAL["SKIN"], PAL["SKIN_D"], 1.05), w1=30, w2=28)
    return f'<g class="vw vw-front">{leg_front("r", 166, -4)}{leg_front("l", 234, 4)}{body}{a_r}{a_l}{head}{braid}</g>'


# ================================================================================================ THREE-QUARTER
def threeq():
    hair_back = '<path d="M94 162 Q90 36 196 30 Q302 38 300 156 Q302 222 272 244 L124 244 Q92 226 94 162z" fill="url(#mm4-hair)"/>'
    ear = f'<ellipse cx="118" cy="170" rx="17" ry="24" fill="{G("skin")}"/>'
    face = f'<ellipse cx="208" cy="152" rx="90" ry="104" fill="{G("skin")}"/>'
    cheeks = '<ellipse cx="160" cy="208" rx="22" ry="15" fill="url(#mm4-blush)"/><ellipse cx="266" cy="210" rx="17" ry="13" fill="url(#mm4-blush)"/>'
    brows = ('<g class="p-brows"><path d="M156 128 Q178 114 198 122" fill="none" stroke="#2a1c18" stroke-width="5" stroke-linecap="round"/>'
             '<path d="M232 122 Q250 116 268 128" fill="none" stroke="#2a1c18" stroke-width="5" stroke-linecap="round"/></g>')
    nose = (f'<ellipse cx="228" cy="192" rx="11" ry="9" fill="{PAL["SKIN_D"]}" opacity="0.4"/><ellipse cx="225" cy="188" rx="7" ry="5" fill="{PAL["SKIN_L"]}" opacity="0.7"/>'
            f'<path d="M238 184 Q244 192 238 198" fill="none" stroke="{PAL["SKIN_D"]}" stroke-width="3" stroke-linecap="round" opacity="0.5"/>')
    hair_front = ('<path d="M110 156 Q110 40 204 38 Q292 42 296 146 Q280 96 240 84 Q214 80 204 60 Q178 92 138 108 Q120 124 118 160z" fill="url(#mm4-hair)"/>')
    head = (f'<g class="p-head">{hair_back}{ear}{face}{cheeks}{K.eye(178, 160, 22, 24, 18, 3)}{K.eye(248, 160, 17, 23, 16, 3)}'
            f'{brows}{nose}{K.mouths(224, 218, 0.56, "#b04a50")}{hair_front}</g>')
    braid = f'<g class="p-braid">{braid_svg(276, 292, lean=-1)}</g>'
    body = f'<g class="p-body"><rect x="190" y="240" width="36" height="66" rx="12" fill="{PAL["SKIN_D"]}"/>{kurta(6)}</g>'
    a_r = K.arm("r", (122, 320), (98, 450), (82, 556), K.sleeve_front(122, 320, -1, "teal", TEAL_D, 0.95), K.hand_front(82, 556, -1, PAL["SKIN"], PAL["SKIN_D"], 1.05), w1=30, w2=28)
    a_l = K.arm("l", (288, 322), (308, 450), (320, 552), K.sleeve_front(288, 322, 1, "tealf", "#1e5c58", 0.95),
                K.hand_front(320, 552, 1, PAL["SKINF"], PAL["SKINF_D"], 1.05), far=True, w1=30, w2=28)
    return (f'<g class="vw vw-3q" opacity="0">{a_l}{leg_front("l", 240, 12, True)}{leg_front("r", 168, 10)}{body}{a_r}{head}{braid}</g>')


# ================================================================================================ SIDE
HIP, KNEE, ANKLE = (206, 612), (206, 742), (206, 864)


def shoe_side(ax, ay, far):
    g = "shoef" if far else "shoe"
    return (f'<path d="M{ax - 24} 890 Q{ax - 28} 866 {ax - 4} 860 Q{ax + 20} 860 {ax + 30} 872 Q{ax + 50} 876 {ax + 48} 890z" fill="{G(g)}"/>'
            f'<rect x="{ax - 26}" y="885" width="76" height="7" rx="3.5" fill="#c9a12e"/>')


def side():
    head_shape = ("M196 50 C144 50 112 94 112 150 C112 196 128 230 154 248 C172 258 200 260 226 256 C246 252 260 240 266 228 "
                  "Q270 220 268 214 Q268 208 272 204 Q278 202 281 198 Q292 196 289 188 Q286 180 276 176 C280 150 280 110 262 84 C246 62 222 50 196 50 Z")
    hair = ("M270 100 C276 60 240 30 192 30 C134 30 100 76 102 138 C104 180 112 214 126 236 C136 224 150 214 160 206 "
            "C160 184 172 168 188 168 C198 168 204 176 206 186 C214 160 222 132 228 112 C240 118 258 114 270 100 Z")
    ear = f'<ellipse cx="184" cy="176" rx="16" ry="23" fill="{G("skin")}"/>'
    brow = '<g class="p-brows"><path d="M226 128 Q242 120 260 126" fill="none" stroke="#2a1c18" stroke-width="5" stroke-linecap="round"/></g>'
    cheek = '<ellipse cx="232" cy="208" rx="22" ry="16" fill="url(#mm4-blush)"/>'
    head = (f'<g class="p-head"><path d="{head_shape}" fill="{G("skin")}"/>{cheek}{K.eye(248, 160, 15, 23, 15, 4, lash=True)}{brow}'
            f'{K.mouths_side(266, 218, 0.6, "#b04a50")}<path d="{hair}" fill="{G("hair")}"/>{ear}'
            f'<path d="M130 70 Q160 40 210 38" fill="none" stroke="#4a4452" stroke-width="5" stroke-linecap="round" opacity="0.45"/></g>')
    braid = f'<g class="p-braid">{braid_svg(120, 250, lean=-1)}</g>'
    path = ("M144 304 Q200 290 250 302 C272 318 282 344 280 370 C278 396 268 406 268 422 Q278 520 286 640 Q208 658 126 640 "
            "Q132 520 136 420 C128 380 130 330 144 304z")
    body = (f'<g class="p-body"><rect x="182" y="240" width="40" height="70" rx="14" fill="{PAL["SKIN_D"]}"/>'
            f'<path d="{path}" fill="{G("teal")}"/><path d="M258 600 L262 642" stroke="{TEAL_D}" stroke-width="3"/>'
            f'<path d="M244 304 Q236 318 228 320" fill="none" stroke="{TEAL_D}" stroke-width="4"/>{blossom(238, 322, 1.1)}</g>')
    sl_n = K.sleeve_side(206, 316, "teal", TEAL_D, 32, 56)
    sl_f = K.sleeve_side(212, 316, "tealf", "#1e5c58", 32, 56)
    a_near = K.arm("r", (206, 330), (210, 450), (216, 556), sl_n, K.hand_side(216, 556, PAL["SKIN"], PAL["SKIN_D"], 1.05), w1=30, w2=28)
    a_far = K.arm("l", (212, 330), (216, 450), (222, 556), sl_f, K.hand_side(222, 556, PAL["SKINF"], PAL["SKINF_D"], 1.05), far=True, w1=30, w2=28)
    cols = ("#f3f1ee", "#cfcac3", "#ffffff", "#dedad4", "#b8b2aa")
    legs = (K.leg_side("l", True, HIP, KNEE, ANKLE, None, shoe_side, w1=60, w2=52, cols=cols)
            + K.leg_side("r", False, HIP, KNEE, ANKLE, None, shoe_side, w1=60, w2=52, cols=cols))
    return f'<g class="vw vw-side" opacity="0">{braid}{a_far}{legs}{body}{head}{a_near}</g>'


# ================================================================================================ BACK
def back():
    ears = "".join(f'<ellipse cx="{x}" cy="170" rx="17" ry="24" fill="{G("skin")}"/>' for x in (112, 288))
    face = f'<ellipse cx="200" cy="150" rx="92" ry="104" fill="{G("skin")}"/>'
    hair = ('<path d="M106 160 Q100 36 200 32 Q300 36 294 160 Q290 236 230 262 L170 262 Q110 236 106 160z" fill="url(#mm4-hair)"/>'
            '<path d="M150 60 Q200 44 250 60" fill="none" stroke="#4a4452" stroke-width="5" stroke-linecap="round" opacity="0.45"/>'
            + "".join(f'<path d="M{x} 70 Q{200 + (x - 200) * 0.4:.0f} 180 200 250" fill="none" stroke="#2c2733" stroke-width="3" opacity="0.55"/>' for x in (140, 170, 230, 260)))
    head = f'<g class="p-head">{ears}{face}{hair}</g>'
    braid = f'<g class="p-braid">{braid_svg(200, 270, lean=0)}</g>'
    body = (f'<g class="p-body"><rect x="182" y="240" width="36" height="66" rx="12" fill="{PAL["SKIN_D"]}"/>{kurta(flowers=False)}</g>')
    a_r = K.arm("r", (284, 318), (318, 450), (346, 556), K.sleeve_front(284, 318, 1, "teal", TEAL_D, 0.95), K.hand_front(346, 556, -1, PAL["SKIN"], PAL["SKIN_D"], 1.05), w1=30, w2=28)
    a_l = K.arm("l", (116, 318), (82, 450), (54, 556), K.sleeve_front(116, 318, -1, "teal", TEAL_D, 0.95), K.hand_front(54, 556, 1, PAL["SKIN"], PAL["SKIN_D"], 1.05), w1=30, w2=28)
    return f'<g class="vw vw-back" opacity="0">{leg_front("r", 234, 4)}{leg_front("l", 166, -4)}{body}{a_r}{a_l}{head}{braid}</g>'


def svg():
    K.uid = 0
    shadow = '<ellipse class="p-shadow" cx="200" cy="890" rx="110" ry="14" fill="url(#mm4-shade)"/>'
    return (f'<svg class="mom4" viewBox="0 0 400 900" xmlns="http://www.w3.org/2000/svg" overflow="visible">'
            f'<defs>{K.defs()}</defs>{shadow}<g class="p-all">{front()}{threeq()}{side()}{back()}</g></svg>')


PIV = {
    "front": {"head": (200, 246), "braid": (270, 280), "body": (200, 610), "arm-r": (116, 318), "fore-r": (82, 450), "arm-l": (284, 318),
              "fore-l": (318, 450), "leg-r": (166, 612), "leg-l": (234, 612)},
    "3q": {"head": (208, 246), "braid": (276, 282), "body": (206, 610), "arm-r": (122, 320), "fore-r": (98, 450), "arm-l": (288, 322),
           "fore-l": (308, 450), "leg-r": (168, 612), "leg-l": (240, 612)},
    "side": {"head": (202, 250), "braid": (128, 240), "body": (206, 610), "arm-r": (206, 330), "fore-r": (210, 450), "arm-l": (212, 330),
             "fore-l": (216, 450), "leg-r": HIP, "shin-r": KNEE, "foot-r": ANKLE, "leg-l": (HIP[0] + 8, HIP[1]),
             "shin-l": (KNEE[0] + 8, KNEE[1]), "foot-l": (ANKLE[0] + 8, ANKLE[1])},
    "back": {"head": (200, 246), "braid": (200, 262), "body": (200, 610), "arm-r": (284, 318), "fore-r": (318, 450), "arm-l": (116, 318),
             "fore-l": (82, 450), "leg-r": (234, 612), "leg-l": (166, 612)},
}
LEG_LEN = ANKLE[1] - HIP[1]
VIEWS = ("front", "3q", "side", "back")
