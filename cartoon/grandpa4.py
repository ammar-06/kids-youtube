"""Grandpa in the soft style, four rigged views (reference: character/grandpa-turnaround.jpg). Same rig as mo4.py plus p-hat.
Drawn in a 480-wide space (centre x=240) and shifted by -40 so the viewBox is 0 0 400 900 like the other adults. Soles y=893.
"""
from fig4 import Kit

PAL = dict(SKIN="#d7a07a", SKIN_D="#b27852", SKIN_L="#eec3a0", SKINF="#c28a64", SKINF_D="#9c6644")
GRADS = {
    "skin": ("#eec3a0", "#d7a07a", "#b27852"), "skinf": ("#d9a47e", "#c28a64", "#9c6644"),
    "iris": ("#7a4a2a", "#4e2c16", "#24120a"), "sclera": ("#ffffff", "#fbfaf9", "#e3dfdc"),
    "beard": ("#ffffff", "#f3f1ee", "#cfcac4"), "nose": ("#ff8f86", "#e8574f", "#b83a34"), "hat": ("#f2d79a", "#dcb46a", "#b48a44"),
    "denim": ("#5c79b8", "#46619e", "#33497e"), "denimf": ("#4f6aa4", "#3c548a", "#2a3d6a"),
    "boot": ("#a8714a", "#7c4a2b", "#4e2c17"), "bootf": ("#94623e", "#6a3e22", "#422412"),
}
K = Kit("gp4", PAL, GRADS)
K.lid_tones = {"l": (0.48, 0.1), "r": (0.57, 0.96)}     # his face is lighter round the eyes
G = K.G
DENIM, DENIM_D = "#46619e", "#33497e"
VB_H, SOLE = 900, 893
DX = -40
EXTRA = ('<pattern id="gp4-ging" width="22" height="22" patternUnits="userSpaceOnUse"><rect width="22" height="22" fill="#fff4f2"/>'
         '<rect width="22" height="11" fill="#e8443f" opacity="0.55"/><rect width="11" height="22" fill="#e8443f" opacity="0.55"/></pattern>'
         '<pattern id="gp4-gingf" width="22" height="22" patternUnits="userSpaceOnUse"><rect width="22" height="22" fill="#e6d8d6"/>'
         '<rect width="22" height="11" fill="#c8302c" opacity="0.55"/><rect width="11" height="22" fill="#c8302c" opacity="0.55"/></pattern>')
GING, GINGF = "url(#gp4-ging)", "url(#gp4-gingf)"


def arm(side, S, E, Hd, far=False, hand=None):
    (sx, sy), (ex, ey), (hx, hy) = S, E, Hd
    col, dark = (PAL["SKINF"], PAL["SKINF_D"]) if far else (PAL["SKIN"], PAL["SKIN_D"])
    g = GINGF if far else GING
    fc = f"p-fore-{side}"
    cuff = (f'<g transform="translate({ex} {ey})"><ellipse rx="26" ry="16" fill="{g}"/><ellipse rx="26" ry="16" fill="none" stroke="#c23a35" stroke-width="2.5"/></g>')
    return (f'<g class="p-arm-{side}">'
            f'<g class="{fc}">{K.edge(ex, ey, hx, hy, 32, dark)}{K.fill(ex, ey, hx, hy, 32, col, None if far else PAL["SKIN_L"])}{hand}</g>'
            f'<path d="M{sx} {sy} L{ex} {ey}" stroke="#c23a35" stroke-width="47" stroke-linecap="round"/>'
            f'<path d="M{sx} {sy} L{ex} {ey}" stroke="{g}" stroke-width="44" stroke-linecap="round"/>'
            f'<g class="{fc}">{cuff}</g></g>')


def boot_front(x, toe=0, far=False):
    return (f'<path d="M{x - 50 + toe} 893 Q{x - 52 + toe} 790 {x + toe * 0.5} 784 Q{x + 52 + toe} 790 {x + 50 + toe} 893z" fill="{G("bootf" if far else "boot")}"/>'
            f'<rect x="{x - 52 + toe}" y="882" width="104" height="12" rx="6" fill="#3a2214"/>'
            f'<path d="M{x - 42 + toe} 800 Q{x + toe} 790 {x + 42 + toe} 800" fill="none" stroke="#a8714a" stroke-width="5" stroke-linecap="round" opacity="0.7"/>')


def leg_front(side, x, toe=0, far=False):
    return (f'<g class="p-leg-{side}"><rect x="{x - 50}" y="700" width="100" height="112" rx="30" fill="{G("denimf" if far else "denim")}"/>'
            f'<rect x="{x - 48}" y="770" width="96" height="26" rx="10" fill="#5c79b8"/>{boot_front(x, toe, far)}</g>')


def overalls(dx=0, front_pocket=True):
    a = lambda v: v + dx
    out = (f'<path d="M{a(150)} 500 L{a(330)} 500 L{a(338)} 600 Q{a(350)} 640 {a(350)} 770 L{a(244)} 770 L{a(240)} 742 L{a(236)} 770 L{a(130)} 770 Q{a(130)} 640 {a(142)} 600z" fill="{G("denim")}"/>'
           f'<path d="M{a(150)} 500 L{a(188)} 452 M{a(330)} 500 L{a(292)} 452" stroke="{DENIM_D}" stroke-width="30" stroke-linecap="round"/>'
           f'<path d="M{a(150)} 500 L{a(188)} 452 M{a(330)} 500 L{a(292)} 452" stroke="{DENIM}" stroke-width="24" stroke-linecap="round"/>'
           f'<path d="M{a(240)} 660 L{a(240)} 742" stroke="{DENIM_D}" stroke-width="4"/>')
    if front_pocket:
        out += (f'<circle cx="{a(168)}" cy="512" r="12" fill="#ffd23a" stroke="#c9a114" stroke-width="3"/>'
                f'<circle cx="{a(312)}" cy="512" r="12" fill="#ffd23a" stroke="#c9a114" stroke-width="3"/>'
                f'<rect x="{a(196)}" y="540" width="88" height="66" rx="12" fill="{DENIM}" stroke="#8aa3d6" stroke-width="2.5" stroke-dasharray="6 5"/>'
                f'<path d="M{a(150)} 600 Q{a(240)} 612 {a(330)} 600" fill="none" stroke="#8aa3d6" stroke-width="2.5" stroke-dasharray="6 5" opacity="0.8"/>')
    return out


def shirt(dx=0):
    a = lambda v: v + dx
    p = f"M{a(140)} 450 Q{a(240)} 430 {a(340)} 450 Q{a(372)} 462 {a(378)} 500 L{a(362)} 690 Q{a(240)} 712 {a(118)} 690 L{a(102)} 500 Q{a(108)} 462 {a(140)} 450z"
    return f'<path d="{p}" fill="{GING}"/><path d="{p}" fill="#000" opacity="0.06"/>'


def hat(cx, dy=-16, tilt=0, back=False):
    crown = f"M{cx - 96} 128 Q{cx - 98} 14 {cx} 2 Q{cx + 98} 14 {cx + 96} 128 Q{cx} 150 {cx - 96} 128z"
    K.uid += 1
    cid = f"gp4-crown{K.uid}"
    return (f'<g class="p-hat"><g transform="translate(0 {dy}) rotate({tilt} {cx} 134)">'
            f'<ellipse cx="{cx}" cy="134" rx="212" ry="48" fill="{G("hat")}"/>'
            f'<path d="M{cx - 212} 138 Q{cx} 196 {cx + 212} 138" fill="none" stroke="#b48a44" stroke-width="4" opacity="0.5"/>'
            f'<clipPath id="{cid}"><path d="{crown}"/></clipPath><path d="{crown}" fill="{G("hat")}"/>'
            f'<g clip-path="url(#{cid})">'
            + "".join(f'<path d="M{x} 0 Q{x + (x - cx) * 0.12:.0f} 70 {x + (x - cx) * 0.08:.0f} 140" fill="none" stroke="#c99f55" stroke-width="2" opacity="0.5"/>' for x in range(cx - 72, cx + 80, 22))
            + f'<path d="M{cx - 100} 94 Q{cx} 116 {cx + 100} 94 L{cx + 100} 118 Q{cx} 140 {cx - 100} 118z" fill="#d8322c"/></g></g></g>')


def brows(x1, x2, y=186):
    from family2d import fluff_path
    return (f'<g class="p-brows"><path d="{fluff_path(x1, y, 40, 17, 180, 360, 10, 0.18)} Q{x1 + 20} {y + 10} {x1} {y + 10} Q{x1 - 26} {y + 12} {x1 - 40} {y}z" fill="{G("beard")}"/>'
            f'<path d="{fluff_path(x2, y, 40, 17, 180, 360, 10, 0.18)} Q{x2 + 22} {y + 12} {x2} {y + 10} Q{x2 - 22} {y + 10} {x2 - 40} {y}z" fill="{G("beard")}"/></g>')


def stache(cx, y=300, s=1.35):
    return (f'<g class="p-stache"><g transform="translate({cx} {y}) scale({s}) translate({-cx} {-y})">'
            f'<path d="M{cx} 290 Q{cx - 34} 272 {cx - 64} 286 Q{cx - 90} 300 {cx - 80} 322 Q{cx - 50} 314 {cx - 26} 318 Q{cx - 8} 316 {cx} 306 '
            f'Q{cx + 8} 316 {cx + 26} 318 Q{cx + 50} 314 {cx + 80} 322 Q{cx + 90} 300 {cx + 64} 286 Q{cx + 34} 272 {cx} 290z" fill="{G("beard")}"/>'
            f'<path d="M{cx - 52} 300 q20 -6 40 2 M{cx + 12} 302 q20 -8 40 -2" fill="none" stroke="#d8d3cc" stroke-width="3" stroke-linecap="round"/></g></g>')


def beard(cx, w=136):
    return (f'<path d="M{cx - w} 250 Q{cx - w - 2} 360 {cx - 80} 410 Q{cx - 40} 446 {cx} 448 Q{cx + 40} 446 {cx + 80} 410 Q{cx + w + 2} 360 {cx + w} 250 '
            f'Q{cx + 110} 300 {cx + 60} 302 Q{cx} 296 {cx - 60} 302 Q{cx - 110} 300 {cx - w} 250z" fill="{G("beard")}"/>'
            + "".join(f'<path d="M{cx + x} {y} q{dx} 14 0 28" fill="none" stroke="#d8d3cc" stroke-width="3" stroke-linecap="round"/>'
                      for x, y, dx in ((-90, 340, -6), (-50, 380, -5), (0, 400, 0), (50, 380, 5), (90, 340, 6), (-26, 350, -4), (26, 350, 4))))


def nose(cx, y=266, r=30):
    return f'<circle cx="{cx}" cy="{y}" r="{r}" fill="{G("nose")}"/><ellipse cx="{cx - 9}" cy="{y - 10}" rx="10" ry="7" fill="#fff" opacity="0.4"/>'


HAND = lambda x, y, sg, far=False: K.hand_front(x, y, sg, PAL["SKINF"] if far else PAL["SKIN"], PAL["SKINF_D"] if far else PAL["SKIN_D"], 1.35)


# ================================================================================================ FRONT
def front():
    cx = 240
    ears = "".join(f'<ellipse cx="{x}" cy="250" rx="24" ry="34" fill="{G("skin")}"/><ellipse cx="{x + (5 if x < cx else -5)}" cy="252" rx="11" ry="18" fill="{PAL["SKIN_D"]}" opacity="0.5"/>' for x in (100, 380))
    face = f'<ellipse cx="{cx}" cy="262" rx="140" ry="132" fill="{G("skin")}"/>'
    side_hair = "".join(f'<path d="M{x} 200 q{-s * 22} 40 {-s * 8} 96 q{s * 14} -10 {s * 20} -40 q{-s * 2} -30 {-s * 12} -56z" fill="{G("beard")}"/>' for x, s in ((116, 1), (364, -1)))
    cheeks = '<ellipse cx="146" cy="262" rx="30" ry="22" fill="url(#gp4-blush)"/><ellipse cx="334" cy="262" rx="30" ry="22" fill="url(#gp4-blush)"/>'
    head = (f'<g class="p-head">{ears}{face}{side_hair}{cheeks}{K.eye(190, 222, 19, 21, 17)}{K.eye(290, 222, 19, 21, 17)}{brows(186, 294)}'
            f'{beard(cx)}{K.mouths(cx, 318, 0.75)}{stache(cx)}{nose(cx)}{hat(cx)}</g>')
    body = f'<g class="p-body">{shirt()}{overalls()}<path d="M206 440 L240 476 L274 440" fill="#fff4f2" stroke="#c23a35" stroke-width="3"/></g>'
    a_r = arm("r", (122, 462), (84, 560), (62, 650), hand=HAND(62, 650, -1))
    a_l = arm("l", (358, 462), (396, 560), (418, 650), hand=HAND(418, 650, 1))
    return f'<g class="vw vw-front"><g transform="translate({DX} 0)">{leg_front("r", 186, -4)}{leg_front("l", 294, 4)}{body}{a_r}{a_l}{head}</g></g>'


# ================================================================================================ THREE-QUARTER
def threeq():
    cx = 252
    ear = f'<ellipse cx="116" cy="254" rx="24" ry="34" fill="{G("skin")}"/><ellipse cx="121" cy="256" rx="11" ry="18" fill="{PAL["SKIN_D"]}" opacity="0.5"/>'
    face = f'<ellipse cx="{cx}" cy="264" rx="138" ry="132" fill="{G("skin")}"/>'
    side_hair = f'<path d="M132 200 q-22 40 -8 96 q14 -10 20 -40 q-2 -30 -12 -56z" fill="{G("beard")}"/>'
    cheeks = '<ellipse cx="166" cy="264" rx="30" ry="22" fill="url(#gp4-blush)"/><ellipse cx="346" cy="266" rx="22" ry="18" fill="url(#gp4-blush)"/>'
    head = (f'<g class="p-head">{ear}{face}{side_hair}{cheeks}{K.eye(214, 224, 19, 21, 17, 3)}{K.eye(306, 226, 15, 20, 14, 3)}{brows(212, 308)}'
            f'{beard(cx + 14, 128)}{K.mouths(cx + 22, 318, 0.7)}{stache(cx + 22, 300, 1.25)}{nose(cx + 34, 266, 28)}{hat(cx + 4, tilt=-2)}</g>')
    body = f'<g class="p-body">{shirt(8)}{overalls(10)}<path d="M222 440 L256 476 L290 440" fill="#fff4f2" stroke="#c23a35" stroke-width="3"/></g>'
    a_r = arm("r", (132, 464), (102, 560), (84, 650), hand=HAND(84, 650, -1))
    a_l = arm("l", (362, 466), (386, 560), (396, 646), far=True, hand=HAND(396, 646, 1, True))
    return (f'<g class="vw vw-3q" opacity="0"><g transform="translate({DX} 0)">{a_l}{leg_front("l", 300, 14, True)}{leg_front("r", 196, 10)}'
            f'{body}{a_r}{head}</g></g>')


# ================================================================================================ SIDE
HIP, KNEE, ANKLE = (246, 704), (246, 776), (246, 846)


def boot_side(ax, ay, far):
    g = "bootf" if far else "boot"
    return (f'<path d="M{ax - 40} 893 Q{ax - 44} 800 {ax - 30} 790 L{ax + 26} 790 Q{ax + 36} 830 {ax + 40} 848 Q{ax + 74} 852 {ax + 76} 893z" fill="{G(g)}"/>'
            f'<rect x="{ax - 42}" y="882" width="120" height="12" rx="6" fill="#3a2214"/>'
            + ("" if far else f'<path d="M{ax - 32} 804 L{ax + 26} 804" stroke="#a8714a" stroke-width="5" stroke-linecap="round" opacity="0.7"/>'))


def side():
    cx = 250
    head_shape = (f"M240 128 C170 128 112 176 110 246 C108 316 140 370 196 392 C230 404 270 402 300 388 C326 374 340 352 344 330 "
                  f"C348 298 350 268 346 240 C340 176 300 128 240 128 Z")
    ear = f'<ellipse cx="218" cy="262" rx="22" ry="32" fill="{G("skin")}"/><ellipse cx="222" cy="264" rx="10" ry="17" fill="{PAL["SKIN_D"]}" opacity="0.5"/>'
    back_hair = f'<path d="M122 210 Q100 260 116 316 Q140 346 170 340 Q150 300 160 250 Q150 226 122 210z" fill="{G("beard")}"/>'
    side_beard = (f'<path d="M226 300 Q214 360 250 412 Q290 452 334 438 Q366 420 360 370 Q352 330 340 308 Q320 326 296 322 Q260 318 246 296z" fill="{G("beard")}"/>'
                  + "".join(f'<path d="M{x} {y} q-4 14 0 28" fill="none" stroke="#d8d3cc" stroke-width="3" stroke-linecap="round"/>' for x, y in ((270, 360), (300, 384), (330, 370), (290, 410))))
    side_stache = f'<path d="M318 300 Q350 290 368 304 Q376 320 356 324 Q336 316 318 318z" fill="{G("beard")}"/>'
    brow = (f'<g class="p-brows"><path d="M292 218 Q312 200 340 210 Q336 222 316 224 Q302 226 292 218z" fill="{G("beard")}"/></g>')
    side_hair = (f'<path d="M108 196 Q160 150 236 156 Q226 236 240 276 Q216 296 226 336 Q206 372 200 394 C142 374 106 318 108 250z" fill="{G("beard")}"/>'
                 + "".join(f'<path d="M{x} {y} q-6 16 2 30" fill="none" stroke="#d8d3cc" stroke-width="3" stroke-linecap="round"/>' for x, y in ((150, 250), (180, 300), (140, 320), (196, 230))))
    head = (f'<g class="p-head">{back_hair}<path d="{head_shape}" fill="{G("skin")}"/>{side_hair}<ellipse cx="300" cy="286" rx="26" ry="18" fill="url(#gp4-blush)"/>'
            f'{K.eye(318, 246, 13, 19, 12, 3)}{brow}{side_beard}{K.mouths_side(350, 334, 0.7)}{side_stache}{nose(356, 272, 24)}{ear}'
            f'{hat(cx - 6, -10, 8)}</g>')
    belly = ("M168 452 Q232 432 288 448 C330 470 352 540 350 610 C348 680 326 740 300 770 L176 770 C160 720 154 640 156 560 C158 500 160 470 168 452z")
    neck = (f'<path d="M204 372 L268 372 L274 462 L198 462z" fill="{G("skin")}"/>'
            f'<path d="M204 372 L268 372 L270 400 Q236 414 202 400z" fill="{PAL["SKIN_D"]}" opacity="0.35"/>')
    body = (f'<g class="p-body">{neck}<path d="{belly}" fill="{GING}"/>'
            f'<path d="M180 520 L300 500 C330 530 346 580 346 630 C344 700 326 750 300 772 L176 772 C162 720 158 640 160 560z" fill="{G("denim")}"/>'
            f'<path d="M236 452 L256 520" stroke="{DENIM_D}" stroke-width="28" stroke-linecap="round"/><path d="M236 452 L256 520" stroke="{DENIM}" stroke-width="22" stroke-linecap="round"/>'
            f'<circle cx="258" cy="522" r="11" fill="#ffd23a" stroke="#c9a114" stroke-width="3"/>'
            f'<path d="M318 560 Q330 600 326 640" fill="none" stroke="#8aa3d6" stroke-width="2.5" stroke-dasharray="6 5"/></g>')
    a_near = arm("r", (244, 474), (250, 566), (258, 652), hand=K.hand_side(258, 652, PAL["SKIN"], PAL["SKIN_D"], 1.3))
    a_far = arm("l", (250, 474), (256, 566), (264, 652), far=True, hand=K.hand_side(264, 652, PAL["SKINF"], PAL["SKINF_D"], 1.3))
    cols = ("#46619e", "#33497e", "#5c79b8", "#3c548a", "#2a3d6a")
    legs = (K.leg_side("l", True, HIP, KNEE, ANKLE, None, boot_side, w1=84, w2=78, cols=cols)
            + K.leg_side("r", False, HIP, KNEE, ANKLE, None, boot_side, w1=84, w2=78, cols=cols))
    return f'<g class="vw vw-side" opacity="0"><g transform="translate({DX} 0)">{a_far}{legs}{body}{head}{a_near}</g></g>'


# ================================================================================================ BACK
def back():
    cx = 240
    ears = "".join(f'<ellipse cx="{x}" cy="254" rx="24" ry="34" fill="{G("skin")}"/>' for x in (100, 380))
    face = f'<ellipse cx="{cx}" cy="262" rx="140" ry="132" fill="{G("skin")}"/>'
    from family2d import fluff_path
    hair = (f'<path d="{fluff_path(cx, 262, 141, 133, 0, 360, 36, 0.04)} Z" fill="{G("beard")}"/>'
            f'<path d="M104 300 Q92 380 126 424 Q150 410 140 360z M376 300 Q388 380 354 424 Q330 410 340 360z" fill="{G("beard")}"/>'
            + "".join(f'<path d="M{x} {y} q-6 18 2 34" fill="none" stroke="#d8d3cc" stroke-width="3" stroke-linecap="round"/>' for x, y in ((160, 260), (210, 300), (270, 300), (320, 260), (240, 240))))
    head = f'<g class="p-head">{ears}{face}{hair}{hat(cx)}</g>'
    straps = (f'<path d="M180 450 L240 520 L300 450" fill="none" stroke="{DENIM_D}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/>'
              f'<path d="M180 450 L240 520 L300 450" fill="none" stroke="{DENIM}" stroke-width="24" stroke-linecap="round" stroke-linejoin="round"/>')
    pockets = "".join(f'<path d="M{x - 30} 660 L{x + 30} 660 L{x + 28} 712 Q{x} 722 {x - 28} 712z" fill="none" stroke="#8aa3d6" stroke-width="2.5" stroke-dasharray="6 5"/>' for x in (190, 290))
    neck = (f'<path d="M200 360 L280 360 L286 470 L194 470z" fill="{G("skin")}"/>'
            f'<path d="M200 360 L280 360 L282 404 Q240 420 198 404z" fill="{PAL["SKIN_D"]}" opacity="0.35"/>')
    body = (f'<g class="p-body">{neck}{shirt()}<path d="M140 520 L340 520 L346 600 Q352 640 350 770 L244 770 L240 742 L236 770 L130 770 Q130 640 136 600z" fill="{G("denim")}"/>'
            f'{straps}{pockets}</g>')
    a_r = arm("r", (358, 462), (396, 560), (418, 650), hand=HAND(418, 650, -1))
    a_l = arm("l", (122, 462), (84, 560), (62, 650), hand=HAND(62, 650, 1))
    return f'<g class="vw vw-back" opacity="0"><g transform="translate({DX} 0)">{leg_front("r", 294, 4)}{leg_front("l", 186, -4)}{body}{a_r}{a_l}{head}</g></g>'


def svg():
    K.uid = 0
    shadow = '<ellipse class="p-shadow" cx="200" cy="891" rx="150" ry="16" fill="url(#gp4-shade)"/>'
    return (f'<svg class="grandpa4" viewBox="0 0 400 900" xmlns="http://www.w3.org/2000/svg" overflow="visible">'
            f'<defs>{K.defs(EXTRA)}</defs>{shadow}<g class="p-all">{front()}{threeq()}{side()}{back()}</g></svg>')


def _s(d):
    return {k: ((v[0] + DX, v[1]) if isinstance(v, tuple) else v) for k, v in d.items()}


PIV = {
    "front": _s({"head": (240, 440), "hat": (240, 120), "stache": (240, 300), "body": (240, 700), "arm-r": (122, 462), "fore-r": (84, 560),
                 "arm-l": (358, 462), "fore-l": (396, 560), "leg-r": (186, 708), "leg-l": (294, 708)}),
    "3q": _s({"head": (250, 440), "hat": (256, 120), "stache": (274, 300), "body": (248, 700), "arm-r": (132, 464), "fore-r": (102, 560),
              "arm-l": (362, 466), "fore-l": (386, 560), "leg-r": (196, 708), "leg-l": (300, 708)}),
    "side": _s({"head": (250, 444), "hat": (244, 124), "body": (246, 700), "arm-r": (244, 474), "fore-r": (250, 566), "arm-l": (250, 474),
                "fore-l": (256, 566), "leg-r": HIP, "shin-r": KNEE, "foot-r": ANKLE, "leg-l": (HIP[0] + 8, HIP[1]),
                "shin-l": (KNEE[0] + 8, KNEE[1]), "foot-l": (ANKLE[0] + 8, ANKLE[1])}),
    "back": _s({"head": (240, 440), "hat": (240, 120), "body": (240, 700), "arm-r": (358, 462), "fore-r": (396, 560), "arm-l": (122, 462),
                "fore-l": (84, 560), "leg-r": (294, 708), "leg-l": (186, 708)}),
}
LEG_LEN = ANKLE[1] - HIP[1]
VIEWS = ("front", "3q", "side", "back")
