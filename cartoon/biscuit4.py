"""Biscuit the puppy in the soft style, four rigged views (reference: character/biscuit-turnaround.jpg).
He stands upright like the kids, so the same walk/run solver drives him. Extra parts: p-tail (wags), p-ear-r / p-ear-l (flop).
viewBox 0 0 400 640, soles at y=632. 3q and side face screen-right. White patch: around his left eye and inside his right ear.
"""
import math
from fig4 import Kit

FUR, FUR_D, FUR_L, FURF, FURF_D = "#d9a15a", "#a8702f", "#f0c27e", "#c48d48", "#94602a"
WHITE = "#fbf0de"
PAL = dict(SKIN=FUR, SKIN_D=FUR_D, SKIN_L=FUR_L, SKINF=FURF, SKINF_D=FURF_D)
GRADS = {
    "skin": ("#f2c784", FUR, "#b07535"), "skinf": ("#dcaa64", FURF, "#9c6a30"),
    "white": ("#ffffff", WHITE, "#e4d3bb"), "muzzle": ("#fbe2b8", "#f0c88c", "#d9a868"),
    "sclera": ("#ffffff", "#fbfaf9", "#e3dfdc"), "iris": ("#e39a44", "#b56a22", "#5e300c"),
    "nose": ("#6a4a40", "#3e2620", "#1e100c"), "collar": ("#ff6a5e", "#d8322c", "#9e1d18"),
    "bone": ("#fff3a0", "#ffd23a", "#d9a10e"), "pad": ("#9a7466", "#7a5446", "#55362a"),
}
K = Kit("b4", PAL, GRADS)
G = K.G


def fluff(cx, cy, rx, ry, a0=0, a1=360, n=40, bump=0.03):
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        r = 1 + (bump if i % 2 else 0)
        pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(1, len(pts) - 1, 2):
        d += f" Q{pts[i][0]:.1f} {pts[i][1]:.1f} {pts[i + 1][0]:.1f} {pts[i + 1][1]:.1f}"
    return d + "z"


def tag(x, y, s=1.0):
    return (f'<path d="M{x} {y - 16 * s:.0f} v10" stroke="#c9a114" stroke-width="3"/>'
            f'<g transform="translate({x} {y}) scale({s})"><path d="M-17 -5 a6 6 0 1 1 5 -5 h24 a6 6 0 1 1 5 5 a6 6 0 1 1 -5 5 h-24 a6 6 0 1 1 -5 -5z" fill="{G("bone")}"/></g>')


def paw_front(hx, hy, far=False):
    g = G("skinf" if far else "skin")
    return (f'<g transform="translate({hx} {hy})"><ellipse cx="0" cy="4" rx="22" ry="21" fill="{g}"/>'
            f'<path d="M-8 14 v8 M0 15 v9 M8 14 v8" stroke="{FURF_D if far else FUR_D}" stroke-width="2.6" stroke-linecap="round" opacity="0.7"/></g>')


def paw_side(hx, hy, far=False):
    g = G("skinf" if far else "skin")
    return (f'<g transform="translate({hx} {hy})"><ellipse cx="4" cy="4" rx="22" ry="20" fill="{g}"/>'
            f'<path d="M14 12 q6 4 4 10 M6 16 q4 4 2 8" fill="none" stroke="{FURF_D if far else FUR_D}" stroke-width="2.6" stroke-linecap="round" opacity="0.7"/></g>')


def foot_front(x, far=False, back=False):
    g = G("skinf" if far else "skin")
    dk = FURF_D if far else FUR_D
    toes = "" if back else (f'<path d="M{x - 13} 616 v14 M{x} 614 v17 M{x + 13} 616 v14" stroke="{dk}" stroke-width="3" stroke-linecap="round" opacity="0.65"/>')
    return f'<ellipse cx="{x}" cy="612" rx="37" ry="22" fill="{g}"/><path d="M{x - 34} 618 Q{x} 640 {x + 34} 618" fill="none" stroke="{dk}" stroke-width="3" opacity="0.35"/>{toes}'


def leg_front(side, x, far=False, back=False):
    g = G("skinf" if far else "skin")
    return (f'<g class="p-leg-{side}"><rect x="{x - 27}" y="506" width="54" height="104" rx="24" fill="{g}"/>'
            + ("" if far else f'<rect x="{x - 18}" y="526" width="8" height="54" rx="4" fill="{FUR_L}" opacity="0.5"/>')
            + f'{foot_front(x, far, back)}</g>')


def ear(side, d, white=False, far=False):
    """floppy ear hanging from the top of the head; d = svg path"""
    w = f'<path d="{white}" fill="{G("white")}"/>' if white else ""
    return f'<g class="p-ear-{side}"><path d="{d}" fill="{G("skinf" if far else "skin")}"/>{w}</g>'


def body_front(dx=0):
    a = lambda v: v + dx
    torso = (f'<path d="M{a(140)} 300 Q{a(200)} 286 {a(260)} 300 Q{a(300)} 360 {a(300)} 440 Q{a(298)} 530 {a(200)} 540 '
             f'Q{a(102)} 530 {a(100)} 440 Q{a(100)} 360 {a(140)} 300z" fill="{G("skin")}"/>'
             f'<ellipse cx="{a(200)}" cy="446" rx="62" ry="78" fill="{FUR_L}" opacity="0.45"/>')
    return torso


def collar_front(dx=0, back=False, cut=1.0):
    a = lambda v: v + dx
    c = (f'<path d="M{a(128)} 296 Q{a(200)} 322 {a(272)} 296 L{a(274)} 316 Q{a(200)} 344 {a(126)} 316z" fill="{G("collar")}"/>')
    return c + ("" if back else tag(a(200), 352))


# ================================================================================================ FRONT
def front():
    ears = (ear("r", "M100 100 Q38 96 26 174 Q18 250 58 276 Q94 284 108 242 Q118 186 132 128z",
                "M94 132 Q54 142 46 194 Q42 248 66 260 Q92 258 100 224 Q106 180 116 144z")
            + ear("l", "M300 100 Q362 96 374 174 Q382 250 342 276 Q306 284 292 242 Q282 186 268 128z"))
    face = (f'<path d="{fluff(200, 182, 120, 112)}" fill="{G("skin")}"/>'
            f'<ellipse cx="252" cy="160" rx="50" ry="56" fill="{G("white")}" transform="rotate(-20 252 160)"/>'
            f'<ellipse cx="200" cy="244" rx="58" ry="40" fill="{G("muzzle")}"/>')
    cheeks = '<ellipse cx="128" cy="236" rx="24" ry="15" fill="url(#b4-blush)"/><ellipse cx="272" cy="236" rx="24" ry="15" fill="url(#b4-blush)"/>'
    brows = (f'<g class="p-brows"><path d="M128 132 Q148 120 170 128" fill="none" stroke="{FUR_D}" stroke-width="5" stroke-linecap="round"/>'
             f'<path d="M230 128 Q252 120 272 132" fill="none" stroke="#c9a77a" stroke-width="5" stroke-linecap="round"/></g>')
    nose = (f'<ellipse cx="200" cy="226" rx="24" ry="17" fill="{G("nose")}"/><ellipse cx="193" cy="219" rx="8" ry="4.5" fill="#fff" opacity="0.35"/>'
            f'<path d="M200 242 v10" stroke="#5a3a30" stroke-width="3.5" stroke-linecap="round"/>')
    head = (f'<g class="p-head">{ears}{face}{cheeks}{K.eye(154, 178, 26, 28, 22)}{K.eye(246, 178, 26, 28, 22, lid="white")}{brows}'
            f'{K.mouths(200, 262, 0.72)}{nose}</g>')
    body = f'<g class="p-body">{body_front()}{collar_front()}</g>'
    a_r = K.arm("r", (130, 352), (112, 418), (110, 478), "", paw_front(110, 478), w1=42, w2=38)
    a_l = K.arm("l", (270, 352), (288, 418), (290, 478), "", paw_front(290, 478), w1=42, w2=38)
    return f'<g class="vw vw-front">{leg_front("r", 160)}{leg_front("l", 240)}{body}{a_r}{a_l}{head}</g>'


# ================================================================================================ THREE-QUARTER
def threeq():
    tail = f'<g class="p-tail"><path d="M118 450 Q86 440 80 400 Q78 372 94 362 Q104 392 110 414 Q118 432 136 436z" fill="{G("skinf")}"/></g>'
    ears = (ear("r", "M106 98 Q44 94 32 172 Q24 248 64 274 Q100 282 114 240 Q124 184 138 126z",
                "M100 130 Q60 140 52 192 Q48 246 72 258 Q98 256 106 222 Q112 178 122 142z")
            + ear("l", "M296 104 Q336 108 344 168 Q350 224 326 246 Q304 252 296 222 Q290 176 278 132z", far=True))
    face = (f'<path d="{fluff(204, 182, 116, 112)}" fill="{G("skin")}"/>'
            f'<ellipse cx="268" cy="160" rx="44" ry="54" fill="{G("white")}" transform="rotate(-18 268 160)"/>'
            f'<ellipse cx="234" cy="244" rx="56" ry="40" fill="{G("muzzle")}"/>')
    cheeks = '<ellipse cx="146" cy="238" rx="24" ry="15" fill="url(#b4-blush)"/><ellipse cx="294" cy="236" rx="18" ry="13" fill="url(#b4-blush)"/>'
    brows = (f'<g class="p-brows"><path d="M150 132 Q170 120 192 128" fill="none" stroke="{FUR_D}" stroke-width="5" stroke-linecap="round"/>'
             f'<path d="M250 128 Q268 120 286 130" fill="none" stroke="#c9a77a" stroke-width="5" stroke-linecap="round"/></g>')
    nose = (f'<ellipse cx="246" cy="224" rx="23" ry="17" fill="{G("nose")}"/><ellipse cx="240" cy="217" rx="8" ry="4.5" fill="#fff" opacity="0.35"/>'
            f'<path d="M244 240 v10" stroke="#5a3a30" stroke-width="3.5" stroke-linecap="round"/>')
    head = (f'<g class="p-head">{ears}{face}{cheeks}{K.eye(176, 178, 26, 28, 22, 4)}{K.eye(268, 178, 21, 27, 19, 3, lid="white")}{brows}'
            f'{K.mouths(240, 262, 0.66)}{nose}</g>')
    body = f'<g class="p-body">{body_front(6)}{collar_front(8)}</g>'
    a_r = K.arm("r", (136, 354), (122, 420), (122, 478), "", paw_front(122, 478), w1=42, w2=38)
    a_l = K.arm("l", (278, 356), (292, 418), (294, 474), "", paw_front(294, 474, True), far=True, w1=40, w2=36)
    return (f'<g class="vw vw-3q" opacity="0">{tail}{a_l}{leg_front("l", 248, far=True)}{leg_front("r", 168)}{body}{a_r}{head}</g>')


# ================================================================================================ SIDE (facing screen-right)
HIP, KNEE, ANKLE = (200, 540), (200, 578), (200, 608)


def foot_side(ax, ay, far):
    g = G("skinf" if far else "skin")
    dk = FURF_D if far else FUR_D
    return (f'<ellipse cx="{ax + 12}" cy="{ay + 4}" rx="38" ry="21" fill="{g}"/>'
            f'<path d="M{ax + 34} {ay + 2} q8 8 2 18 M{ax + 24} {ay + 8} q6 6 2 14" fill="none" stroke="{dk}" stroke-width="3" stroke-linecap="round" opacity="0.6"/>')


def side():
    tail = f'<g class="p-tail"><path d="M136 448 Q92 450 76 408 Q66 376 84 360 Q98 392 108 410 Q120 428 142 426z" fill="{G("skin")}"/></g>'
    skull = fluff(186, 182, 112, 110, 0, 360, 40, 0.03)
    snout = "M236 206 Q296 196 318 214 Q332 228 322 246 Q306 268 262 272 Q232 272 220 250z"
    face = (f'<path d="{skull}" fill="{G("skin")}"/><path d="{snout}" fill="{G("skin")}"/>'
            f'<ellipse cx="282" cy="252" rx="40" ry="20" fill="{G("muzzle")}"/>')
    eye = K.eye(262, 176, 18, 28, 18, 5, lid="white")
    patch = f'<ellipse cx="262" cy="168" rx="34" ry="44" fill="{G("white")}" transform="rotate(-12 262 168)"/>'
    brow = f'<g class="p-brows"><path d="M246 128 Q262 120 280 128" fill="none" stroke="#c9a77a" stroke-width="5" stroke-linecap="round"/></g>'
    nose = f'<ellipse cx="324" cy="222" rx="14" ry="13" fill="{G("nose")}"/><ellipse cx="321" cy="216" rx="5" ry="3.5" fill="#fff" opacity="0.35"/>'
    cheek = '<ellipse cx="236" cy="236" rx="24" ry="16" fill="url(#b4-blush)"/>'
    near_ear = ear("r", "M160 90 Q110 92 104 160 Q100 232 128 262 Q156 270 170 236 Q178 186 186 120z",
                   "M150 118 Q124 130 120 178 Q118 226 136 242 Q154 242 160 214 Q166 176 168 136z")
    head = (f'<g transform="translate(10 0)"><g class="p-head">{face}{patch}{cheek}{eye}{brow}{K.mouths_side(300, 254, 0.7, "#7a3a2a")}{nose}'
            f'{near_ear}</g></g>')
    torso = (f'<path d="M148 300 Q210 284 258 304 Q292 360 290 440 Q286 530 206 542 Q126 534 118 448 Q114 360 148 300z" fill="{G("skin")}"/>'
             f'<ellipse cx="236" cy="446" rx="34" ry="74" fill="{FUR_L}" opacity="0.4"/>')
    collar = (f'<path d="M150 296 Q206 316 256 298 L260 318 Q206 340 148 316z" fill="{G("collar")}"/>{tag(254, 346, 0.85)}')
    body = f'<g class="p-body">{torso}{collar}</g>'
    a_near = K.arm("r", (210, 360), (214, 424), (220, 480), "", paw_side(220, 480), w1=42, w2=38)
    a_far = K.arm("l", (216, 360), (220, 424), (226, 480), "", paw_side(226, 480, True), far=True, w1=40, w2=36)
    legs = (K.leg_side("l", True, HIP, KNEE, ANKLE, "", foot_side, w1=52, w2=46)
            + K.leg_side("r", False, HIP, KNEE, ANKLE, "", foot_side, w1=52, w2=46))
    return f'<g class="vw vw-side" opacity="0">{tail}{a_far}{legs}{body}{head}{a_near}</g>'


# ================================================================================================ BACK
def back():
    ears = (ear("r", "M300 100 Q362 96 374 174 Q382 250 342 276 Q306 284 292 242 Q282 186 268 128z")
            + ear("l", "M100 100 Q38 96 26 174 Q18 250 58 276 Q94 284 108 242 Q118 186 132 128z"))
    head = (f'<g class="p-head"><path d="{fluff(200, 182, 120, 112)}" fill="{G("skin")}"/>'
            f'<path d="M150 110 Q200 92 250 110" fill="none" stroke="{FUR_L}" stroke-width="8" stroke-linecap="round" opacity="0.5"/>{ears}</g>')
    tail = f'<g class="p-tail"><path d="M186 470 Q176 420 186 384 Q196 366 210 372 Q218 404 216 440 Q214 470 202 480z" fill="{G("skin")}" stroke="{FUR_D}" stroke-width="3" stroke-opacity="0.6"/>' \
           f'<path d="M198 382 Q204 410 204 450" fill="none" stroke="{FUR_L}" stroke-width="6" stroke-linecap="round" opacity="0.5"/></g>'
    body = f'<g class="p-body">{body_front().split("<ellipse")[0]}{collar_front(back=True)}</g>'
    a_r = K.arm("r", (270, 352), (288, 418), (290, 478), "", paw_front(290, 478), w1=42, w2=38)
    a_l = K.arm("l", (130, 352), (112, 418), (110, 478), "", paw_front(110, 478), w1=42, w2=38)
    return (f'<g class="vw vw-back" opacity="0">{leg_front("r", 240, back=True)}{leg_front("l", 160, back=True)}{body}{tail}{a_r}{a_l}{head}</g>')


def svg():
    K.uid = 0
    shadow = '<ellipse class="p-shadow" cx="200" cy="630" rx="116" ry="14" fill="url(#b4-shade)"/>'
    return (f'<svg class="biscuit4" viewBox="0 0 400 640" xmlns="http://www.w3.org/2000/svg" overflow="visible">'
            f'<defs>{K.defs()}</defs>{shadow}<g class="p-all">{front()}{threeq()}{side()}{back()}</g></svg>')


PIV = {
    "front": {"head": (200, 300), "ear-r": (112, 112), "ear-l": (288, 112), "body": (200, 530), "arm-r": (130, 352), "fore-r": (112, 418),
              "arm-l": (270, 352), "fore-l": (288, 418), "leg-r": (160, 516), "leg-l": (240, 516)},
    "3q": {"head": (206, 300), "ear-r": (114, 110), "ear-l": (290, 112), "tail": (130, 440), "body": (206, 530), "arm-r": (136, 354),
           "fore-r": (122, 420), "arm-l": (278, 356), "fore-l": (292, 418), "leg-r": (168, 516), "leg-l": (248, 516)},
    "side": {"head": (200, 304), "ear-r": (170, 108), "tail": (138, 436), "body": (206, 530), "arm-r": (210, 360), "fore-r": (214, 424),
             "arm-l": (216, 360), "fore-l": (220, 424), "leg-r": HIP, "shin-r": KNEE, "foot-r": ANKLE, "leg-l": (HIP[0] + 8, HIP[1]),
             "shin-l": (KNEE[0] + 8, KNEE[1]), "foot-l": (ANKLE[0] + 8, ANKLE[1])},
    "back": {"head": (200, 300), "ear-r": (288, 112), "ear-l": (112, 112), "tail": (204, 470), "body": (200, 530), "arm-r": (270, 352),
             "fore-r": (288, 418), "arm-l": (130, 352), "fore-l": (112, 418), "leg-r": (240, 516), "leg-l": (160, 516)},
}
LEG_LEN = ANKLE[1] - HIP[1]
VIEWS = ("front", "3q", "side", "back")
