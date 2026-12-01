"""Zara in the soft style, four rigged views (reference: character/zara-turnaround.jpg). Same rig as mo4.py.
viewBox 0 0 400 640, soles at y=632. 3q and side face screen-right. Her flower clip is on her right side.
"""
from fig4 import Kit

PAL = dict(SKIN="#cf9168", SKIN_D="#ad6e47", SKIN_L="#e8b48c", SKINF="#bb7f57", SKINF_D="#9a603c")
GRADS = {
    "skin": ("#e8b48c", "#cf9168", "#ad6e47"), "skinf": ("#d39e78", "#bb7f57", "#9a603c"),
    "hair": ("#3a3440", "#141118", "#060508"), "iris": ("#a8683a", "#7a4524", "#3e2010"),
    "sclera": ("#ffffff", "#fbfaf9", "#e3dfdc"), "sock": ("#ffffff", "#f2f0ee", "#d6d2cf"), "sockf": ("#f2f0ee", "#e4e1de", "#c9c5c1"),
    "shoe": ("#ffc8de", "#f2a3c2", "#d97ea4"), "shoef": ("#f2b4cc", "#de8fb0", "#bf6c90"),
    "flower": ("#d0b0f4", "#a374d6", "#7c4cb8"),
}
K = Kit("z4", PAL, GRADS)
G = K.G
PURPLE, PURPLE_D, DOT = "#9b6ad0", "#7a4cb0", "#f4eefc"
EXTRA = (f'<pattern id="z4-dots" width="30" height="30" patternUnits="userSpaceOnUse"><rect width="30" height="30" fill="{PURPLE}"/>'
         f'<circle cx="7" cy="7" r="4.2" fill="{DOT}"/><circle cx="22" cy="22" r="4.2" fill="{DOT}"/></pattern>'
         f'<pattern id="z4-dotsf" width="30" height="30" patternUnits="userSpaceOnUse"><rect width="30" height="30" fill="#8558ba"/>'
         f'<circle cx="7" cy="7" r="4.2" fill="#ddd2ec"/><circle cx="22" cy="22" r="4.2" fill="#ddd2ec"/></pattern>'
         '<linearGradient id="z4-dshade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity="0.16"/>'
         '<stop offset="0.45" stop-color="#fff" stop-opacity="0.1"/><stop offset="1" stop-color="#000" stop-opacity="0.2"/></linearGradient>')
DOTS, DOTSF = "url(#z4-dots)", "url(#z4-dotsf)"


def flower(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})">' + "".join(
        f'<ellipse cx="0" cy="-17" rx="12" ry="19" fill="{G("flower")}" transform="rotate({a})"/>' for a in range(0, 360, 60))
        + '<circle r="10" fill="#7c4cb8"/><circle r="5" fill="#c9a6ee"/></g>')


def shoe_front(x, toe=0, back=False, far=False):
    g = "shoef" if far else "shoe"
    strap = "" if back else f'<path d="M{x - 18 + toe} 610 L{x + 20 + toe} 610" stroke="#d97ea4" stroke-width="5" stroke-linecap="round"/>'
    return (f'<path d="M{x - 30 + toe} 632 Q{x - 32 + toe} 604 {x + toe} 602 Q{x + 32 + toe} 604 {x + 30 + toe} 632z" fill="{G(g)}"/>'
            f'<rect x="{x - 31 + toe}" y="627" width="62" height="7" rx="3.5" fill="#c9688f"/>{strap}')


def leg_front(side, x, toe=0, far=False, back=False):
    sk = G("skinf") if far else G("skin")
    return (f'<g class="p-leg-{side}"><rect x="{x - 18}" y="530" width="36" height="74" rx="15" fill="{sk}"/>'
            + ("" if far else f'<rect x="{x - 12}" y="548" width="7" height="36" rx="3.5" fill="{PAL["SKIN_L"]}" opacity="0.5"/>')
            + f'<rect x="{x - 20}" y="584" width="40" height="24" rx="9" fill="{G("sockf" if far else "sock")}"/>{shoe_front(x, toe, back, far)}</g>')


def dress_front(dx=0, shift=0, pattern=DOTS):
    a = lambda v: v + dx
    path = (f"M{a(150)} 344 Q{a(200)} 334 {a(250)} 344 Q{a(284)} 354 {a(290)} 384 L{a(284)} 440 Q{a(316) + shift} 520 {a(322) + shift} 556 "
            f"Q{a(200)} 584 {a(78) - shift} 556 Q{a(84) - shift} 520 {a(116)} 440 L{a(110)} 384 Q{a(116)} 354 {a(150)} 344z")
    return (f'<path d="{path}" fill="{pattern}"/><path d="{path}" fill="url(#z4-dshade)"/>'
            f'<path d="M{a(116)} 446 Q{a(200)} 458 {a(284)} 446" fill="none" stroke="{PURPLE_D}" stroke-width="3" opacity="0.6"/>'
            f'<path d="M{a(176)} 340 Q{a(200)} 352 {a(224)} 340" fill="none" stroke="{PURPLE_D}" stroke-width="5" stroke-linecap="round"/>')


# ================================================================================================ FRONT
def front():
    hair_back = ('<path d="M66 210 Q62 88 200 72 Q338 88 334 210 L340 318 Q300 332 278 314 L278 232 L122 232 L122 314 Q100 332 60 318z" fill="url(#z4-hair)"/>')
    face = f'<ellipse cx="200" cy="204" rx="124" ry="122" fill="{G("skin")}"/>'
    cheeks = '<ellipse cx="126" cy="270" rx="30" ry="20" fill="url(#z4-blush)"/><ellipse cx="274" cy="270" rx="30" ry="20" fill="url(#z4-blush)"/>'
    brows = ('<g class="p-brows"><path d="M124 170 Q150 158 176 166" fill="none" stroke="#2a1c18" stroke-width="6" stroke-linecap="round"/>'
             '<path d="M224 166 Q250 158 276 170" fill="none" stroke="#2a1c18" stroke-width="6" stroke-linecap="round"/></g>')
    nose = (f'<ellipse cx="200" cy="252" rx="12" ry="9" fill="{PAL["SKIN_D"]}" opacity="0.4"/><ellipse cx="197" cy="248" rx="7" ry="5" fill="{PAL["SKIN_L"]}" opacity="0.7"/>')
    fringe = ('<path d="M72 202 Q78 88 200 78 Q322 88 328 202 Q302 158 264 148 Q216 138 180 116 Q152 148 114 158 Q88 170 72 202z" fill="url(#z4-hair)"/>'
              '<path d="M190 82 Q208 108 250 118" fill="none" stroke="#4a4452" stroke-width="5" stroke-linecap="round" opacity="0.5"/>'
              '<path d="M110 118 Q140 94 180 88" fill="none" stroke="#4a4452" stroke-width="4" stroke-linecap="round" opacity="0.35"/>')
    head = (f'<g class="p-head">{hair_back}{face}{cheeks}{K.eye(152, 214, 30, 33, 25, lash=False)}{K.eye(248, 214, 30, 33, 25)}{brows}{nose}'
            f'{K.mouths(200, 284, 0.75)}{fringe}<g class="p-tuft">{flower(96, 120)}</g></g>')
    body = f'<g class="p-body"><rect x="180" y="300" width="40" height="50" rx="14" fill="{PAL["SKIN_D"]}"/>{dress_front()}</g>'
    a_r = K.arm("r", (116, 362), (80, 430), (54, 484), K.sleeve_front(116, 362, -1, "flower", PURPLE_D).replace(G("flower"), DOTS),
                K.hand_front(54, 484, -1, PAL["SKIN"], PAL["SKIN_D"]))
    a_l = K.arm("l", (284, 362), (320, 430), (346, 484), K.sleeve_front(284, 362, 1, "flower", PURPLE_D).replace(G("flower"), DOTS),
                K.hand_front(346, 484, 1, PAL["SKIN"], PAL["SKIN_D"]))
    return f'<g class="vw vw-front">{leg_front("r", 164, -4)}{leg_front("l", 236, 4)}{body}{a_r}{a_l}{head}</g>'


# ================================================================================================ THREE-QUARTER (turned to screen-right)
def threeq():
    hair_back = ('<path d="M54 214 Q48 86 194 70 Q330 80 334 204 L338 300 Q314 322 294 306 L290 236 L118 236 L116 316 Q90 334 50 320z" fill="url(#z4-hair)"/>')
    face = f'<ellipse cx="210" cy="206" rx="122" ry="122" fill="{G("skin")}"/>'
    cheeks = '<ellipse cx="140" cy="272" rx="30" ry="20" fill="url(#z4-blush)"/><ellipse cx="292" cy="274" rx="22" ry="17" fill="url(#z4-blush)"/>'
    brows = ('<g class="p-brows"><path d="M142 170 Q168 158 194 166" fill="none" stroke="#2a1c18" stroke-width="6" stroke-linecap="round"/>'
             '<path d="M244 168 Q264 160 286 170" fill="none" stroke="#2a1c18" stroke-width="6" stroke-linecap="round"/></g>')
    nose = (f'<ellipse cx="238" cy="252" rx="12" ry="9" fill="{PAL["SKIN_D"]}" opacity="0.4"/><ellipse cx="235" cy="248" rx="7" ry="5" fill="{PAL["SKIN_L"]}" opacity="0.7"/>'
            f'<path d="M248 244 Q255 252 248 259" fill="none" stroke="{PAL["SKIN_D"]}" stroke-width="3" stroke-linecap="round" opacity="0.5"/>')
    fringe = ('<path d="M66 214 Q66 86 196 76 Q322 84 330 198 Q306 160 270 150 Q226 138 190 114 Q160 148 124 158 Q96 172 86 214 Q76 216 66 214z" fill="url(#z4-hair)"/>'
              '<path d="M200 80 Q222 106 262 116" fill="none" stroke="#4a4452" stroke-width="5" stroke-linecap="round" opacity="0.5"/>')
    head = (f'<g class="p-head">{hair_back}{face}{cheeks}{K.eye(176, 214, 30, 33, 25, 4)}{K.eye(268, 216, 24, 32, 22, 3)}{brows}{nose}'
            f'{K.mouths(234, 286, 0.7)}{fringe}<g class="p-tuft">{flower(118, 116)}</g></g>')
    body = f'<g class="p-body"><rect x="188" y="300" width="40" height="50" rx="14" fill="{PAL["SKIN_D"]}"/>{dress_front(6, 0)}</g>'
    a_r = K.arm("r", (122, 364), (98, 432), (84, 486), K.sleeve_front(122, 364, -1, "flower", PURPLE_D).replace(G("flower"), DOTS),
                K.hand_front(84, 486, -1, PAL["SKIN"], PAL["SKIN_D"]))
    a_l = K.arm("l", (284, 366), (304, 432), (316, 484), K.sleeve_front(284, 366, 1, "flower", "#5c3690").replace(G("flower"), DOTSF),
                K.hand_front(316, 484, 1, PAL["SKINF"], PAL["SKINF_D"]), far=True)
    return (f'<g class="vw vw-3q" opacity="0">{a_l}{leg_front("l", 240, 12, far=True)}{leg_front("r", 168, 10)}{body}{a_r}{head}</g>')


# ================================================================================================ SIDE (facing screen-right)
HIP, KNEE, ANKLE = (206, 540), (206, 580), (206, 610)


def shoe_side(ax, ay, far):
    g = "shoef" if far else "shoe"
    return (f'<path d="M{ax - 24} 632 Q{ax - 28} 606 {ax - 4} 600 Q{ax + 18} 598 {ax + 28} 612 Q{ax + 48} 616 {ax + 46} 632z" fill="{G(g)}"/>'
            f'<rect x="{ax - 26}" y="627" width="74" height="7" rx="3.5" fill="#c9688f"/>'
            + ("" if far else f'<path d="M{ax - 4} 604 Q{ax + 8} 612 {ax + 22} 606" fill="none" stroke="#d97ea4" stroke-width="5" stroke-linecap="round"/>'))


def side():
    head_shape = ("M190 88 C118 88 62 146 64 214 C66 270 96 312 130 328 C150 336 180 340 232 338 C262 338 286 326 294 308 "
                  "Q300 298 298 290 Q296 282 302 276 Q308 272 312 268 Q328 264 325 254 Q322 242 308 236 C314 206 314 150 286 118 C262 94 226 88 190 88 Z")
    # bob seen from the side: round crown, straight cut at the jaw, fringe over the forehead
    bob = ("M296 150 C312 92 258 40 182 42 C92 44 40 122 44 214 C46 260 58 300 74 330 L198 330 C200 300 198 268 192 250 "
           "C206 236 214 214 216 196 C224 178 232 166 240 158 C258 170 282 166 296 150 Z")
    brow = '<g class="p-brows"><path d="M252 172 Q270 162 290 170" fill="none" stroke="#2a1c18" stroke-width="6" stroke-linecap="round"/></g>'
    cheek = '<ellipse cx="252" cy="274" rx="30" ry="22" fill="url(#z4-blush)"/>'
    head = (f'<g transform="translate(14 0)"><g class="p-head"><path d="{head_shape}" fill="{G("skin")}"/>{cheek}{K.eye(272, 216, 20, 31, 20, 5)}{brow}'
            f'{K.mouths_side(298, 290, 0.8)}<path d="{bob}" fill="{G("hair")}"/>'
            f'<path d="M100 120 Q140 76 196 66" fill="none" stroke="#4a4452" stroke-width="6" stroke-linecap="round" opacity="0.45"/>'
            f'<g class="p-tuft">{flower(206, 108)}</g></g></g>')
    bodice = (f'<path d="M156 346 Q204 334 246 346 C270 362 280 400 278 450 L150 450 C146 404 148 366 156 346z" fill="{DOTS}"/>'
              f'<path d="M156 346 Q204 334 246 346 C270 362 280 400 278 450 L150 450 C146 404 148 366 156 346z" fill="url(#z4-dshade)"/>')
    skirt = (f'<g class="p-skirt"><path d="M150 444 L278 444 Q300 500 312 558 Q214 576 124 558 Q132 500 150 444z" fill="{DOTS}"/>'
             f'<path d="M150 444 L278 444 Q300 500 312 558 Q214 576 124 558 Q132 500 150 444z" fill="url(#z4-dshade)"/>'
             f'<path d="M150 448 Q214 458 278 448" fill="none" stroke="{PURPLE_D}" stroke-width="3" opacity="0.6"/></g>')
    body = f'<g class="p-body"><rect x="186" y="300" width="50" height="50" rx="16" fill="{PAL["SKIN_D"]}"/>{bodice}{skirt}</g>'
    sl_n = K.sleeve_side(212, 360, "flower", PURPLE_D).replace(G("flower"), DOTS)
    sl_f = K.sleeve_side(218, 360, "flower", "#5c3690").replace(G("flower"), DOTSF)
    a_near = K.arm("r", (212, 376), (216, 436), (222, 490), sl_n, K.hand_side(222, 490, PAL["SKIN"], PAL["SKIN_D"]))
    a_far = K.arm("l", (218, 376), (222, 436), (228, 490), sl_f, K.hand_side(228, 490, PAL["SKINF"], PAL["SKINF_D"]), far=True)
    legs = (K.leg_side("l", True, HIP, KNEE, ANKLE, "sock", shoe_side) + K.leg_side("r", False, HIP, KNEE, ANKLE, "sock", shoe_side))
    return f'<g class="vw vw-side" opacity="0">{a_far}{legs}{body}{head}{a_near}</g>'


# ================================================================================================ BACK
def back():
    face = f'<ellipse cx="200" cy="204" rx="124" ry="122" fill="{G("skin")}"/>'
    bob = ('<path d="M64 214 Q58 80 200 70 Q342 80 336 214 L342 320 Q200 344 58 320z" fill="url(#z4-hair)"/>'
           '<path d="M130 100 Q200 80 270 100" fill="none" stroke="#4a4452" stroke-width="6" stroke-linecap="round" opacity="0.45"/>'
           + "".join(f'<path d="M{x} 130 Q{x + 4} 230 {x} 316" fill="none" stroke="#2c2733" stroke-width="3" stroke-linecap="round" opacity="0.6"/>' for x in (130, 170, 210, 250, 290)))
    head = f'<g class="p-head">{face}{bob}<g class="p-tuft">{flower(304, 120)}</g></g>'
    body = f'<g class="p-body"><rect x="180" y="300" width="40" height="50" rx="14" fill="{PAL["SKIN_D"]}"/>{dress_front()}</g>'
    a_r = K.arm("r", (284, 362), (320, 430), (346, 484), K.sleeve_front(284, 362, 1, "flower", PURPLE_D).replace(G("flower"), DOTS),
                K.hand_front(346, 484, -1, PAL["SKIN"], PAL["SKIN_D"]))
    a_l = K.arm("l", (116, 362), (80, 430), (54, 484), K.sleeve_front(116, 362, -1, "flower", PURPLE_D).replace(G("flower"), DOTS),
                K.hand_front(54, 484, 1, PAL["SKIN"], PAL["SKIN_D"]))
    return f'<g class="vw vw-back" opacity="0">{leg_front("r", 236, 4, back=True)}{leg_front("l", 164, -4, back=True)}{body}{a_r}{a_l}{head}</g>'


def svg():
    K.uid = 0
    shadow = '<ellipse class="p-shadow" cx="200" cy="630" rx="112" ry="14" fill="url(#z4-shade)"/>'
    return (f'<svg class="zara4" viewBox="0 0 400 640" xmlns="http://www.w3.org/2000/svg" overflow="visible">'
            f'<defs>{K.defs(EXTRA)}</defs>{shadow}<g class="p-all">{front()}{threeq()}{side()}{back()}</g></svg>')


PIV = {
    "front": {"head": (200, 318), "tuft": (96, 120), "body": (200, 520), "arm-r": (116, 362), "fore-r": (80, 430), "arm-l": (284, 362),
              "fore-l": (320, 430), "leg-r": (164, 540), "leg-l": (236, 540)},
    "3q": {"head": (208, 318), "tuft": (118, 116), "body": (206, 520), "arm-r": (122, 364), "fore-r": (98, 432), "arm-l": (284, 366),
           "fore-l": (304, 432), "leg-r": (168, 540), "leg-l": (240, 540)},
    "side": {"head": (198, 322), "tuft": (206, 108), "body": (212, 520), "skirt": (214, 446), "arm-r": (212, 376), "fore-r": (216, 436),
             "arm-l": (218, 376), "fore-l": (222, 436), "leg-r": HIP, "shin-r": KNEE, "foot-r": ANKLE, "leg-l": (HIP[0] + 8, HIP[1]),
             "shin-l": (KNEE[0] + 8, KNEE[1]), "foot-l": (ANKLE[0] + 8, ANKLE[1])},
    "back": {"head": (200, 318), "tuft": (304, 120), "body": (200, 520), "arm-r": (284, 362), "fore-r": (320, 430), "arm-l": (116, 362),
             "fore-l": (80, 430), "leg-r": (236, 540), "leg-l": (164, 540)},
}
LEG_LEN = ANKLE[1] - HIP[1]
VIEWS = ("front", "3q", "side", "back")
