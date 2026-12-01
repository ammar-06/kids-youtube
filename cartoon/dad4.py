"""Dad in the soft style, four rigged views (reference: character/dad-turnaround.jpg). Same rig as mo4.py.
viewBox 0 0 400 900, soles at y=892. 3q and side face screen-right.
"""
from fig4 import Kit

PAL = dict(SKIN="#cc9068", SKIN_D="#a86c46", SKIN_L="#e6b28c", SKINF="#b87c56", SKINF_D="#925a38")
GRADS = {
    "skin": ("#e6b28c", "#cc9068", "#a86c46"), "skinf": ("#d09a74", "#b87c56", "#925a38"),
    "hair": ("#3a3440", "#141118", "#060508"), "iris": ("#9a5e34", "#6a3a1c", "#2c160a"),
    "sclera": ("#ffffff", "#fbfaf9", "#e3dfdc"), "polo": ("#f4a47a", "#e8875a", "#c46a40"), "polof": ("#e0946c", "#d0784e", "#ad5a34"),
    "jeans": ("#bcd2ee", "#9fbbe0", "#7a98c4"), "jeansf": ("#a8c0e0", "#8aa8d0", "#6884b0"),
    "shoe": ("#ffffff", "#f6f4f0", "#d6d2cc"), "shoef": ("#eeebe7", "#dedad4", "#c4bfb8"),
}
K = Kit("dd4", PAL, GRADS)
G = K.G
POLO_D, COLLAR = "#c46a40", "#f4efe6"
VB_H, SOLE = 900, 892


def shoe_front(x, toe=0, far=False, back=False):
    g = "shoef" if far else "shoe"
    stripes = "" if back else f'<path d="M{x - 12 + toe} 868 l16 -6 M{x - 6 + toe} 876 l16 -6" stroke="#3f7ad6" stroke-width="4" stroke-linecap="round"/>'
    return (f'<path d="M{x - 34 + toe} 890 Q{x - 36 + toe} 860 {x + toe} 856 Q{x + 36 + toe} 860 {x + 34 + toe} 890z" fill="{G(g)}"/>'
            f'<rect x="{x - 35 + toe}" y="884" width="70" height="8" rx="4" fill="#d6d2cc"/>{stripes}')


def leg_front(side, x, toe=0, far=False, back=False):
    j = G("jeansf" if far else "jeans")
    return (f'<g class="p-leg-{side}"><path d="M{x - 40} 600 L{x + 40} 600 L{x + 35} 846 L{x - 35} 846z" fill="{j}"/>'
            f'<rect x="{x - 37}" y="826" width="74" height="24" rx="8" fill="#b6cbe8"/><path d="M{x - 37} 838 L{x + 37} 838" stroke="#8aa8d0" stroke-width="2"/>'
            + ("" if far else f'<path d="M{x - 8} 630 L{x - 6} 820" stroke="#b6cbe8" stroke-width="3" opacity="0.8"/>')
            + f'{shoe_front(x, toe, far, back)}</g>')


def polo(dx=0, collar=True, grad="polo"):
    a = lambda v: v + dx
    path = (f"M{a(136)} 302 Q{a(200)} 292 {a(264)} 302 Q{a(296)} 312 {a(300)} 344 L{a(294)} 606 Q{a(200)} 622 {a(106)} 606 L{a(100)} 344 Q{a(104)} 312 {a(136)} 302z")
    out = f'<path d="{path}" fill="{G(grad)}"/><path d="M{a(106)} 596 Q{a(200)} 612 {a(294)} 596" fill="none" stroke="{POLO_D}" stroke-width="4" opacity="0.6"/>'
    if collar:
        out += (f'<path d="M{a(160)} 296 Q{a(200)} 306 {a(240)} 296 L{a(254)} 334 L{a(212)} 346 L{a(200)} 328 L{a(188)} 346 L{a(146)} 334z" fill="{COLLAR}"/>'
                f'<path d="M{a(200)} 328 L{a(212)} 346 L{a(254)} 334 M{a(200)} 328 L{a(188)} 346 L{a(146)} 334" fill="none" stroke="#d6d0c4" stroke-width="2.5"/>'
                f'<rect x="{a(193)}" y="324" width="14" height="46" rx="4" fill="{COLLAR}"/><circle cx="{a(200)}" cy="342" r="3" fill="#d6d0c4"/><circle cx="{a(200)}" cy="358" r="3" fill="#d6d0c4"/>')
    else:
        out += f'<path d="M{a(164)} 298 Q{a(200)} 312 {a(236)} 298 L{a(236)} 308 Q{a(200)} 322 {a(164)} 308z" fill="{COLLAR}"/>'
    return out


def beard(cx, top_y=170, w=90):
    return (f'<path d="M{cx - w} {top_y} Q{cx - w + 2} {top_y + 80} {cx - 40} {top_y + 102} Q{cx} {top_y + 120} {cx + 40} {top_y + 102} '
            f'Q{cx + w - 2} {top_y + 80} {cx + w} {top_y} Q{cx + w - 8} {top_y + 38} {cx + 62} {top_y + 52} Q{cx + 40} {top_y + 36} {cx} {top_y + 38} '
            f'Q{cx - 40} {top_y + 36} {cx - 62} {top_y + 52} Q{cx - w + 8} {top_y + 38} {cx - w} {top_y}z" fill="{G("hair")}"/>'
            f'<path d="M{cx - 36} {top_y + 44} Q{cx} {top_y + 30} {cx + 36} {top_y + 44} Q{cx + 26} {top_y + 52} {cx} {top_y + 50} Q{cx - 26} {top_y + 52} {cx - 36} {top_y + 44}z" fill="#141118"/>')


ARM = dict(w1=31, w2=29)


# ================================================================================================ FRONT
def front():
    ears = "".join(f'<ellipse cx="{x}" cy="172" rx="18" ry="25" fill="{G("skin")}"/><ellipse cx="{x + (4 if x < 200 else -4)}" cy="174" rx="8" ry="13" fill="{PAL["SKIN_D"]}" opacity="0.5"/>' for x in (110, 290))
    face = f'<ellipse cx="200" cy="160" rx="94" ry="108" fill="{G("skin")}"/>'
    cheeks = '<ellipse cx="146" cy="200" rx="18" ry="12" fill="url(#dd4-blush)"/><ellipse cx="254" cy="200" rx="18" ry="12" fill="url(#dd4-blush)"/>'
    brows = ('<g class="p-brows"><path d="M140 130 Q162 116 184 124" fill="none" stroke="#141118" stroke-width="7" stroke-linecap="round"/>'
             '<path d="M216 124 Q238 116 260 130" fill="none" stroke="#141118" stroke-width="7" stroke-linecap="round"/></g>')
    nose = (f'<ellipse cx="200" cy="196" rx="13" ry="10" fill="{PAL["SKIN_D"]}" opacity="0.4"/><ellipse cx="197" cy="192" rx="8" ry="5" fill="{PAL["SKIN_L"]}" opacity="0.7"/>')
    hair = ('<path d="M108 156 Q102 50 196 40 Q282 36 296 112 Q298 140 292 162 Q284 120 256 106 Q222 98 182 100 Q140 106 118 142z" fill="url(#dd4-hair)"/>'
            '<path d="M140 70 Q190 48 250 62" fill="none" stroke="#4a4452" stroke-width="5" stroke-linecap="round" opacity="0.45"/>')
    head = (f'<g class="p-head">{ears}{face}{cheeks}{K.eye(164, 160, 21, 23, 17)}{K.eye(236, 160, 21, 23, 17)}{brows}{nose}'
            f'{beard(200)}{K.mouths(200, 232, 0.55, "#7a2a28")}{hair}</g>')
    body = f'<g class="p-body"><rect x="179" y="250" width="42" height="60" rx="12" fill="{PAL["SKIN_D"]}"/>{polo()}</g>'
    a_r = K.arm("r", (112, 324), (76, 456), (48, 566), K.sleeve_front(112, 324, -1, "polo", POLO_D, 1.0, 6), K.hand_front(48, 566, -1, PAL["SKIN"], PAL["SKIN_D"], 1.15), **ARM)
    a_l = K.arm("l", (288, 324), (324, 456), (352, 566), K.sleeve_front(288, 324, 1, "polo", POLO_D, 1.0, 6), K.hand_front(352, 566, 1, PAL["SKIN"], PAL["SKIN_D"], 1.15), **ARM)
    return f'<g class="vw vw-front">{leg_front("r", 160, -4)}{leg_front("l", 240, 4)}{body}{a_r}{a_l}{head}</g>'


# ================================================================================================ THREE-QUARTER
def threeq():
    ear = f'<ellipse cx="116" cy="174" rx="18" ry="25" fill="{G("skin")}"/><ellipse cx="120" cy="176" rx="8" ry="13" fill="{PAL["SKIN_D"]}" opacity="0.5"/>'
    face = f'<ellipse cx="208" cy="162" rx="92" ry="108" fill="{G("skin")}"/>'
    cheeks = '<ellipse cx="160" cy="202" rx="18" ry="12" fill="url(#dd4-blush)"/><ellipse cx="266" cy="204" rx="14" ry="10" fill="url(#dd4-blush)"/>'
    brows = ('<g class="p-brows"><path d="M154 132 Q176 118 198 126" fill="none" stroke="#141118" stroke-width="7" stroke-linecap="round"/>'
             '<path d="M232 126 Q250 118 270 132" fill="none" stroke="#141118" stroke-width="7" stroke-linecap="round"/></g>')
    nose = (f'<ellipse cx="230" cy="196" rx="13" ry="10" fill="{PAL["SKIN_D"]}" opacity="0.4"/><ellipse cx="227" cy="192" rx="8" ry="5" fill="{PAL["SKIN_L"]}" opacity="0.7"/>'
            f'<path d="M242 188 Q248 196 242 203" fill="none" stroke="{PAL["SKIN_D"]}" stroke-width="3" stroke-linecap="round" opacity="0.5"/>')
    hair = ('<path d="M112 160 Q104 48 200 38 Q290 36 300 116 Q302 144 296 160 Q288 120 260 106 Q228 98 188 102 Q148 108 128 140 Q120 150 112 160z" fill="url(#dd4-hair)"/>'
            '<path d="M148 68 Q198 46 258 62" fill="none" stroke="#4a4452" stroke-width="5" stroke-linecap="round" opacity="0.45"/>')
    head = (f'<g class="p-head">{ear}{face}{cheeks}{K.eye(178, 162, 21, 23, 17, 3)}{K.eye(250, 162, 17, 22, 15, 3)}{brows}{nose}'
            f'{beard(214, 172, 86)}{K.mouths(224, 234, 0.52, "#7a2a28")}{hair}</g>')
    body = f'<g class="p-body"><rect x="187" y="250" width="42" height="60" rx="12" fill="{PAL["SKIN_D"]}"/>{polo(6)}</g>'
    a_r = K.arm("r", (118, 326), (94, 456), (78, 566), K.sleeve_front(118, 326, -1, "polo", POLO_D, 1.0, 6), K.hand_front(78, 566, -1, PAL["SKIN"], PAL["SKIN_D"], 1.15), **ARM)
    a_l = K.arm("l", (290, 328), (310, 456), (324, 562), K.sleeve_front(290, 328, 1, "polof", "#9a4a28", 1.0, 6),
                K.hand_front(324, 562, 1, PAL["SKINF"], PAL["SKINF_D"], 1.15), far=True, **ARM)
    return (f'<g class="vw vw-3q" opacity="0">{a_l}{leg_front("l", 242, 12, True)}{leg_front("r", 166, 10)}{body}{a_r}{head}</g>')


# ================================================================================================ SIDE
HIP, KNEE, ANKLE = (206, 604), (206, 734), (206, 858)


def shoe_side(ax, ay, far):
    g = "shoef" if far else "shoe"
    return (f'<path d="M{ax - 30} 890 Q{ax - 34} 862 {ax - 8} 854 Q{ax + 20} 852 {ax + 32} 866 Q{ax + 56} 870 {ax + 54} 890z" fill="{G(g)}"/>'
            f'<rect x="{ax - 32}" y="884" width="88" height="8" rx="4" fill="#d6d2cc"/>'
            + ("" if far else f'<path d="M{ax + 2} 872 l16 -8 M{ax + 10} 880 l16 -8" stroke="#3f7ad6" stroke-width="4" stroke-linecap="round"/>'))


def side():
    head_shape = ("M196 54 C140 54 106 100 106 158 C106 206 122 242 150 260 C170 270 200 272 228 268 C250 264 264 252 270 238 "
                  "Q274 230 272 224 Q272 218 276 214 Q282 212 285 208 Q296 206 293 198 Q290 190 280 186 C284 160 284 118 266 90 C250 66 226 54 196 54 Z")
    hair = ("M276 100 C282 62 246 34 196 34 C134 34 98 80 100 146 C102 172 108 196 118 214 C126 196 140 180 156 172 "
            "C160 150 176 136 196 136 C210 136 220 146 222 160 C228 140 234 122 238 110 C250 114 266 112 276 100 Z")
    beard_s = ("M152 188 C150 226 168 262 206 272 C234 278 258 268 270 252 Q276 244 272 238 C262 246 246 250 238 240 "
               "C232 232 238 222 250 222 C246 214 236 210 224 214 C210 220 196 220 186 210 C176 200 176 190 182 178 C172 180 160 182 152 188 Z")
    ear = f'<ellipse cx="180" cy="180" rx="17" ry="24" fill="{G("skin")}"/><ellipse cx="183" cy="182" rx="8" ry="13" fill="{PAL["SKIN_D"]}" opacity="0.5"/>'
    brow = '<g class="p-brows"><path d="M226 134 Q244 124 264 132" fill="none" stroke="#141118" stroke-width="7" stroke-linecap="round"/></g>'
    head = (f'<g class="p-head"><path d="{head_shape}" fill="{G("skin")}"/>{K.eye(250, 166, 15, 22, 14, 4)}{brow}'
            f'<path d="{beard_s}" fill="{G("hair")}"/>{K.mouths_side(270, 234, 0.55, "#7a2a28")}<path d="{hair}" fill="{G("hair")}"/>{ear}'
            f'<path d="M126 74 Q160 44 212 42" fill="none" stroke="#4a4452" stroke-width="5" stroke-linecap="round" opacity="0.45"/></g>')
    path = "M140 304 Q200 290 254 302 C278 318 290 360 290 420 L286 606 Q208 622 128 606 L126 420 C122 370 126 328 140 304z"
    body = (f'<g class="p-body"><rect x="180" y="250" width="50" height="64" rx="14" fill="{PAL["SKIN_D"]}"/><path d="{path}" fill="{G("polo")}"/>'
            f'<path d="M150 300 Q200 286 252 300 L250 312 Q200 300 152 314z" fill="{COLLAR}"/><path d="M248 300 L262 322 L244 330z" fill="{COLLAR}"/></g>')
    sl_n = K.sleeve_side(206, 320, "polo", POLO_D, 34, 62)
    sl_f = K.sleeve_side(212, 320, "polof", "#9a4a28", 34, 62)
    a_near = K.arm("r", (206, 336), (210, 456), (216, 566), sl_n, K.hand_side(216, 566, PAL["SKIN"], PAL["SKIN_D"], 1.15), **ARM)
    a_far = K.arm("l", (212, 336), (216, 456), (222, 566), sl_f, K.hand_side(222, 566, PAL["SKINF"], PAL["SKINF_D"], 1.15), far=True, **ARM)
    cols = ("#9fbbe0", "#7a98c4", "#bcd2ee", "#8aa8d0", "#6884b0")
    legs = (K.leg_side("l", True, HIP, KNEE, ANKLE, None, shoe_side, w1=74, w2=64, cols=cols)
            + K.leg_side("r", False, HIP, KNEE, ANKLE, None, shoe_side, w1=74, w2=64, cols=cols))
    return f'<g class="vw vw-side" opacity="0">{a_far}{legs}{body}{head}{a_near}</g>'


# ================================================================================================ BACK
def back():
    ears = "".join(f'<ellipse cx="{x}" cy="174" rx="18" ry="25" fill="{G("skin")}"/>' for x in (110, 290))
    face = f'<ellipse cx="200" cy="160" rx="94" ry="108" fill="{G("skin")}"/>'
    hair = ('<path d="M108 170 Q100 40 200 36 Q300 40 292 170 Q290 226 250 246 Q200 256 150 246 Q110 226 108 170z" fill="url(#dd4-hair)"/>'
            '<path d="M150 66 Q200 50 250 66" fill="none" stroke="#4a4452" stroke-width="5" stroke-linecap="round" opacity="0.45"/>'
            '<path d="M126 238 Q140 262 160 266 M274 238 Q260 262 240 266" fill="none" stroke="#141118" stroke-width="10" stroke-linecap="round"/>')
    head = f'<g class="p-head">{ears}{face}{hair}</g>'
    pockets = ''.join(f'<path d="M{x - 22} 626 L{x + 22} 626 L{x + 20} 664 L{x} 672 L{x - 20} 664z" fill="none" stroke="#7a98c4" stroke-width="3"/>' for x in (164, 236))
    body = (f'<g class="p-body"><rect x="179" y="250" width="42" height="60" rx="12" fill="{PAL["SKIN_D"]}"/>{polo(collar=False)}</g>')
    a_r = K.arm("r", (288, 324), (324, 456), (352, 566), K.sleeve_front(288, 324, 1, "polo", POLO_D, 1.0, 6), K.hand_front(352, 566, -1, PAL["SKIN"], PAL["SKIN_D"], 1.15), **ARM)
    a_l = K.arm("l", (112, 324), (76, 456), (48, 566), K.sleeve_front(112, 324, -1, "polo", POLO_D, 1.0, 6), K.hand_front(48, 566, 1, PAL["SKIN"], PAL["SKIN_D"], 1.15), **ARM)
    return (f'<g class="vw vw-back" opacity="0">{leg_front("r", 240, 4, back=True)}{leg_front("l", 160, -4, back=True)}{pockets}{body}{a_r}{a_l}{head}</g>')


def svg():
    K.uid = 0
    shadow = '<ellipse class="p-shadow" cx="200" cy="890" rx="120" ry="14" fill="url(#dd4-shade)"/>'
    return (f'<svg class="dad4" viewBox="0 0 400 900" xmlns="http://www.w3.org/2000/svg" overflow="visible">'
            f'<defs>{K.defs()}</defs>{shadow}<g class="p-all">{front()}{threeq()}{side()}{back()}</g></svg>')


PIV = {
    "front": {"head": (200, 260), "body": (200, 600), "arm-r": (112, 324), "fore-r": (76, 456), "arm-l": (288, 324),
              "fore-l": (324, 456), "leg-r": (160, 604), "leg-l": (240, 604)},
    "3q": {"head": (208, 260), "body": (206, 600), "arm-r": (118, 326), "fore-r": (94, 456), "arm-l": (290, 328),
           "fore-l": (310, 456), "leg-r": (166, 604), "leg-l": (242, 604)},
    "side": {"head": (204, 264), "body": (206, 600), "arm-r": (206, 336), "fore-r": (210, 456), "arm-l": (212, 336),
             "fore-l": (216, 456), "leg-r": HIP, "shin-r": KNEE, "foot-r": ANKLE, "leg-l": (HIP[0] + 8, HIP[1]),
             "shin-l": (KNEE[0] + 8, KNEE[1]), "foot-l": (ANKLE[0] + 8, ANKLE[1])},
    "back": {"head": (200, 260), "body": (200, 600), "arm-r": (288, 324), "fore-r": (324, 456), "arm-l": (112, 324),
             "fore-l": (76, 456), "leg-r": (240, 604), "leg-l": (160, 604)},
}
LEG_LEN = ANKLE[1] - HIP[1]
VIEWS = ("front", "3q", "side", "back")
