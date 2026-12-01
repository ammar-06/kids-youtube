"""Mo in the soft shaded style (videos 1-6 look), four rigged views in one SVG: front, 3q, side, back.

Reference: character/mo-turnaround.jpg. viewBox 0 0 400 640, soles at y=632. 3q and side face screen-right;
flip the wrapper (scaleX -1) to face left.

Each view is <g class="vw vw-<view>">; only one is visible at a time. Rig classes are the same in every view:
  p-head, p-tuft, p-body
  p-arm-r / p-fore-r, p-arm-l / p-fore-l      (r = Mo's own right; in 3q/side the right arm is the near one)
  p-leg-r, p-leg-l                            front/3q/back: one piece each
  side view legs bend: p-leg-x (thigh, pivot hip) > p-shin-x (pivot knee) > p-foot-x (pivot ankle)
  face: p-lid (blink: scaleY 0.001 -> 1 from the top), p-pupils, p-brows, p-m-smile / p-m-open / p-m-o / p-m-wide
Limbs are seamless: both edge strokes are drawn under both fills; the forearm (or shin) edge and fill share a
class, so they rotate together. PIV[view][part] = pivot in viewBox units (GSAP svgOrigin).
"""
import math

SKIN, SKIN_D, SKIN_L = "#d9996b", "#b8754c", "#efbd94"
HAIR, HAIR_L = "#141118", "#3a3440"
SHIRT, SHIRT_D, SHIRT_L = "#4cb050", "#35903c", "#74cb72"
SHORTS, SHORTS_D = "#3d4f8f", "#2c3a70"
SHOE, SHOE_D = "#f28a3a", "#d0661c"

GRADS = {
    "skin": (SKIN_L, SKIN, SKIN_D), "shirt": (SHIRT_L, SHIRT, SHIRT_D), "shorts": ("#5466a8", SHORTS, SHORTS_D),
    "hair": (HAIR_L, HAIR, "#060508"), "shoe": ("#ffb070", SHOE, SHOE_D), "iris": ("#a8683a", "#7a4524", "#3e2010"),
    "sock": ("#ffffff", "#f2f0ee", "#d6d2cf"), "sclera": ("#ffffff", "#fbfaf9", "#e3dfdc"),
    # far-side limbs sit in a little shade
    "skinf": ("#dba274", "#c4855a", "#a46840"), "shirtf": ("#58b85a", "#3f9a45", "#2b7a33"),
    "shortsf": ("#47588f", "#33437c", "#242e5c"), "shoef": ("#f09a55", "#dd7a30", "#b55a18"), "sockf": ("#f2f0ee", "#e4e1de", "#c9c5c1"),
}


def defs():
    out = []
    for k, (a, b, c) in GRADS.items():
        out.append(f'<radialGradient id="m4-{k}" cx="40%" cy="32%" r="75%"><stop offset="0" stop-color="{a}"/>'
                   f'<stop offset="0.55" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></radialGradient>')
    out.append('<radialGradient id="m4-blush" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ff6f6f" stop-opacity="0.45"/>'
               '<stop offset="1" stop-color="#ff6f6f" stop-opacity="0"/></radialGradient>')
    out.append('<radialGradient id="m4-shade" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#000" stop-opacity="0.28"/>'
               '<stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>')
    return "".join(out)


def G(k):
    return f"url(#m4-{k})"


def fluff(cx, cy, rx, ry, a0, a1, n, bump):
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        r = 1 + (bump if i % 2 else 0)
        pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(1, len(pts) - 1, 2):
        d += f" Q{pts[i][0]:.1f} {pts[i][1]:.1f} {pts[i + 1][0]:.1f} {pts[i + 1][1]:.1f}"
    return d


# ---------------------------------------------------------------------------------------------- face parts
def eye(uid, cx, cy, rx=31, ry=34, ir=26, look=0, lid="skin"):
    return (f'<g class="p-eye">'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{G("sclera")}"/>'
            f'<clipPath id="m4-ec-{uid}"><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/></clipPath>'
            f'<g clip-path="url(#m4-ec-{uid})"><g class="p-pupils">'
            f'<circle cx="{cx + look}" cy="{cy + 3}" r="{ir}" fill="{G("iris")}"/>'
            f'<circle cx="{cx + look}" cy="{cy + 3}" r="{ir}" fill="none" stroke="#2a150a" stroke-width="2.5" opacity="0.7"/>'
            f'<circle cx="{cx + look}" cy="{cy + 4}" r="{ir * 0.5:.1f}" fill="#130a06"/>'
            f'<ellipse cx="{cx + look + ir * 0.35:.1f}" cy="{cy - ir * 0.35:.1f}" rx="{ir * 0.35:.1f}" ry="{ir * 0.31:.1f}" fill="#fff"/>'
            f'<circle cx="{cx + look - ir * 0.35:.1f}" cy="{cy + ir * 0.5:.1f}" r="{ir * 0.14:.1f}" fill="#fff" opacity="0.9"/>'
            f'</g>'
            f'<ellipse cx="{cx}" cy="{cy - ry - 4}" rx="{rx + 4}" ry="16" fill="#000" opacity="0.12"/>'
            f'<rect class="p-lid" x="{cx - rx - 2}" y="{cy - ry - 2}" width="{2 * rx + 4}" height="{2 * ry + 4}" fill="{G(lid)}" '
            f'transform="matrix(1 0 0 0.001 0 {(cy - ry - 2) * 0.999:.2f})"/>'
            f'</g>'
            f'<path d="M{cx - rx + 2} {cy - ry * 0.55:.1f} Q{cx} {cy - ry - 7} {cx + rx - 2} {cy - ry * 0.55:.1f}" fill="none" stroke="#2b1a14" stroke-width="3.2" stroke-linecap="round" opacity="0.85"/>'
            f'</g>')


def mouths(cx, cy, s=1.0):
    def n(v):
        return f"{v:.1f}"
    w = 26 * s
    smile = (f'<path d="M{n(cx - w)} {n(cy - 4 * s)} Q{cx} {n(cy + 16 * s)} {n(cx + w)} {n(cy - 4 * s)}" fill="none" stroke="#9b3b33" stroke-width="4.5" stroke-linecap="round"/>'
             f'<path d="M{n(cx - 18 * s)} {n(cy + 4 * s)} Q{cx} {n(cy + 14 * s)} {n(cx + 18 * s)} {n(cy + 4 * s)}" fill="none" stroke="#e98c80" stroke-width="3" stroke-linecap="round" opacity="0.6"/>')
    opn = (f'<path d="M{n(cx - 24 * s)} {n(cy - 6 * s)} Q{cx} {n(cy - s)} {n(cx + 24 * s)} {n(cy - 6 * s)} Q{n(cx + 20 * s)} {n(cy + 26 * s)} {cx} {n(cy + 27 * s)} '
           f'Q{n(cx - 20 * s)} {n(cy + 26 * s)} {n(cx - 24 * s)} {n(cy - 6 * s)}z" fill="#6e1d22"/>'
           f'<path d="M{n(cx - 18 * s)} {n(cy - 4 * s)} Q{cx} {cy} {n(cx + 18 * s)} {n(cy - 4 * s)} l{n(-2 * s)} {n(5 * s)} Q{cx} {n(cy + 5 * s)} {n(cx - 16 * s)} {n(cy + s)}z" fill="#fff"/>'
           f'<ellipse cx="{cx}" cy="{n(cy + 18 * s)}" rx="{n(13 * s)}" ry="{n(7 * s)}" fill="#ff7d86"/>')
    o = (f'<ellipse cx="{cx}" cy="{n(cy + 6 * s)}" rx="{n(12 * s)}" ry="{n(16 * s)}" fill="#6e1d22"/>'
         f'<ellipse cx="{cx}" cy="{n(cy + 14 * s)}" rx="{n(8 * s)}" ry="{n(5 * s)}" fill="#ff7d86"/>')
    wide = (f'<path d="M{n(cx - 32 * s)} {n(cy - 8 * s)} Q{cx} {n(cy - 2 * s)} {n(cx + 32 * s)} {n(cy - 8 * s)} Q{n(cx + 28 * s)} {n(cy + 34 * s)} {cx} {n(cy + 35 * s)} '
            f'Q{n(cx - 28 * s)} {n(cy + 34 * s)} {n(cx - 32 * s)} {n(cy - 8 * s)}z" fill="#6e1d22"/>'
            f'<path d="M{n(cx - 24 * s)} {n(cy - 6 * s)} Q{cx} {n(cy - s)} {n(cx + 24 * s)} {n(cy - 6 * s)} l{n(-2 * s)} {n(6 * s)} Q{cx} {n(cy + 5 * s)} {n(cx - 22 * s)} {cy}z" fill="#fff"/>'
            f'<ellipse cx="{cx}" cy="{n(cy + 24 * s)}" rx="{n(17 * s)}" ry="{n(9 * s)}" fill="#ff7d86"/>')
    return (f'<g class="p-m-smile">{smile}</g><g class="p-m-open" opacity="0">{opn}</g>'
            f'<g class="p-m-o" opacity="0">{o}</g><g class="p-m-wide" opacity="0">{wide}</g>')


def rocket(x, y, s, ang, sx=1.0):
    return (f'<g transform="translate({x} {y}) rotate({ang}) scale({s * sx:.2f} {s})" fill="#fafafa">'
            f'<path d="M0 -34 Q14 -18 12 10 L-12 10 Q-14 -18 0 -34z"/>'
            f'<path d="M-12 -2 L-24 16 L-12 12z M12 -2 L24 16 L12 12z"/>'
            f'<path d="M-6 13 Q0 30 6 13z"/>'
            f'<circle cx="0" cy="-10" r="5.5" fill="{SHIRT}"/></g>')


# ---------------------------------------------------------------------------------------------- limbs
def edge(x0, y0, x1, y1, w, dark=SKIN_D):
    return f'<path d="M{x0} {y0} L{x1} {y1}" stroke="{dark}" stroke-width="{w + 3}" stroke-linecap="round"/>'


def fill(x0, y0, x1, y1, w, col=SKIN, light=SKIN_L, off=-4):
    out = f'<path d="M{x0} {y0} L{x1} {y1}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
    if light:
        out += f'<path d="M{x0 + off} {y0} L{x1 + off} {y1}" stroke="{light}" stroke-width="{w * 0.3:.0f}" stroke-linecap="round" opacity="0.55"/>'
    return out


def hand_front(hx, hy, sg, col=SKIN, dark=SKIN_D):
    """mitten hand; sg = -1 for the hand on screen-left (thumb towards the body)"""
    return (f'<g transform="translate({hx} {hy}) rotate({-sg * 28})">'
            f'<path d="M-15 -4 Q-17 22 -6 30 Q4 36 13 28 Q19 16 16 -4 Q0 -12 -15 -4z" fill="{col}" stroke="{dark}" stroke-width="2"/>'
            f'<path d="M{-sg * 14} 0 Q{-sg * 26} 8 {-sg * 20} 18 Q{-sg * 14} 16 {-sg * 11} 10" fill="{col}" stroke="{dark}" stroke-width="2"/>'
            f'<path d="M-6 22 v6 M1 24 v7 M8 22 v6" stroke="{dark}" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/></g>')


def hand_side(hx, hy, col=SKIN, dark=SKIN_D):
    return (f'<g transform="translate({hx} {hy}) rotate(-6)">'
            f'<path d="M-14 -6 Q-17 20 -7 30 Q5 36 13 27 Q18 14 15 -6 Q0 -12 -14 -6z" fill="{col}" stroke="{dark}" stroke-width="2"/>'
            f'<path d="M11 0 Q24 6 21 18 Q15 18 11 11" fill="{col}" stroke="{dark}" stroke-width="2"/>'
            f'<path d="M-6 22 v6 M1 24 v7" stroke="{dark}" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/></g>')


def arm(side, S, E, Hd, sleeve, hand, col=SKIN, dark=SKIN_D, light=SKIN_L, w1=27, w2=25):
    (sx, sy), (ex, ey), (hx, hy) = S, E, Hd
    fc = f"p-fore-{side}"
    return (f'<g class="p-arm-{side}">'
            f'{edge(sx, sy, ex, ey, w1, dark)}<g class="{fc}">{edge(ex, ey, hx, hy, w2, dark)}</g>'
            f'{fill(sx, sy, ex, ey, w1, col, light)}<g class="{fc}">{fill(ex, ey, hx, hy, w2, col, light)}{hand}</g>'
            f'{sleeve}</g>')


def sleeve_front(sx, sy, sg, grad="shirt", hem=SHIRT_D):
    return (f'<path d="M{sx - sg * 30} {sy - 22} Q{sx + sg * 26} {sy - 30} {sx + sg * 42} {sy + 30} Q{sx + sg * 26} {sy + 46} {sx + sg * 4} {sy + 52} '
            f'Q{sx - sg * 22} {sy + 30} {sx - sg * 30} {sy - 22}z" fill="{G(grad)}"/>'
            f'<path d="M{sx + sg * 42} {sy + 30} Q{sx + sg * 26} {sy + 46} {sx + sg * 4} {sy + 52}" fill="none" stroke="{hem}" stroke-width="6" stroke-linecap="round"/>')


def leg_front(side, x, toe=0, grad_skin=None, shoe="shoe", sock="sock", back=False):
    """one-piece leg; toe = sideways shift of the shoe (3q feet point a little to the right)"""
    sk = SKIN if grad_skin is None else G(grad_skin)
    laces = "" if back else (f'<path d="M{x - 10 + toe} 607 l20 0 M{x - 12 + toe} 615 l24 0" stroke="#fff" stroke-width="3.5" stroke-linecap="round"/>')
    heel = (f'<rect x="{x - 9 + toe}" y="598" width="18" height="16" rx="7" fill="#fafafa" opacity="0.9"/>') if back else ""
    return (f'<g class="p-leg-{side}">'
            f'<rect x="{x - 19}" y="540" width="38" height="64" rx="16" fill="{sk}"/>'
            f'<rect x="{x - 13}" y="550" width="8" height="40" rx="4" fill="{SKIN_L}" opacity="0.5"/>'
            f'<rect x="{x - 21}" y="584" width="42" height="24" rx="9" fill="{G(sock)}"/>'
            f'<path d="M{x - 34 + toe} 632 Q{x - 36 + toe} 600 {x + toe} 598 Q{x + 36 + toe} 600 {x + 34 + toe} 632z" fill="{G(shoe)}"/>'
            f'<rect x="{x - 36 + toe}" y="625" width="72" height="9" rx="4.5" fill="#fafafa"/>{laces}{heel}</g>')


# ================================================================================================ FRONT
def front():
    cx, cy = 200, 196
    hair_back = f'<path d="{fluff(cx, cy - 18, 136, 128, 160, 380, 26, 0.045)} Z" fill="{G("hair")}"/>'
    ears = "".join(f'<ellipse cx="{x}" cy="232" rx="27" ry="34" fill="{G("skin")}"/>'
                   f'<ellipse cx="{x + (5 if x < 200 else -5)}" cy="234" rx="13" ry="19" fill="{SKIN_D}" opacity="0.55"/>' for x in (72, 328))
    face = f'<ellipse cx="{cx}" cy="{cy + 18}" rx="128" ry="124" fill="{G("skin")}"/>'
    cheeks = ('<ellipse cx="118" cy="262" rx="34" ry="24" fill="url(#m4-blush)"/><ellipse cx="282" cy="262" rx="34" ry="24" fill="url(#m4-blush)"/>')
    nose = (f'<ellipse cx="{cx}" cy="250" rx="17" ry="14" fill="{SKIN_D}" opacity="0.45"/><ellipse cx="{cx - 3}" cy="246" rx="11" ry="8" fill="{SKIN_L}" opacity="0.8"/>')
    brows = ('<g class="p-brows"><path d="M118 160 Q146 146 172 156" fill="none" stroke="#5b3a2a" stroke-width="6" stroke-linecap="round"/>'
             '<path d="M228 156 Q254 146 282 160" fill="none" stroke="#5b3a2a" stroke-width="6" stroke-linecap="round"/></g>')
    cap = (f'<path d="M66 214 Q58 120 112 76 Q160 40 214 46 Q290 52 326 110 Q344 150 336 214 '
           f'Q326 170 300 150 Q288 176 262 132 Q236 150 214 142 Q196 152 158 128 Q128 150 110 138 Q86 160 66 214z" fill="{G("hair")}"/>')
    fringe = (f'<path d="M150 70 Q208 40 262 74 Q232 72 222 100 Q236 128 216 150 Q206 118 180 108 Q170 96 150 70z" fill="{HAIR_L}" opacity="0.25"/>'
              + "".join(f'<path d="M{x} {y} q{dx} {dy} {dx * 2} {dy * 2.4}" fill="none" stroke="#2c2733" stroke-width="3" stroke-linecap="round" opacity="0.7"/>'
                        for x, y, dx, dy in ((126, 104, 6, 12), (160, 84, 8, 12), (240, 80, 8, 12), (282, 104, 6, 12), (204, 70, 6, 14))))
    tuft = f'<g class="p-tuft"><path d="M180 64 Q182 26 214 8 Q206 34 222 44 Q232 18 262 12 Q244 40 250 70 Q216 54 180 64z" fill="{G("hair")}"/></g>'
    shine = '<path d="M120 102 Q154 70 196 64" fill="none" stroke="#6a6276" stroke-width="7" stroke-linecap="round" opacity="0.28"/>'
    rim = f'<path d="{fluff(cx, cy - 22, 134, 126, 196, 344, 30, 0.035)}" fill="none" stroke="{HAIR}" stroke-width="10" stroke-linecap="round" opacity="0.9"/>'
    head = (f'<g class="p-head">{hair_back}{ears}{face}{cheeks}{nose}{eye("fr", 152, 212)}{eye("fl", 248, 212)}{brows}'
            f'<g class="p-mouth">{mouths(200, 286)}</g>{rim}{cap}{fringe}{tuft}{shine}</g>')
    torso = (f'<path d="M150 342 Q200 334 250 342 Q290 352 296 384 L290 512 Q200 530 110 512 L104 384 Q110 352 150 342z" fill="{G("shirt")}"/>'
             f'<path d="M110 504 Q200 522 290 504 L290 512 Q200 530 110 512z" fill="{SHIRT_D}" opacity="0.7"/>'
             f'<path d="M172 340 Q200 354 228 340" fill="none" stroke="{SHIRT_D}" stroke-width="7" stroke-linecap="round"/>{rocket(206, 432, 1.35, 35)}')
    shorts = (f'<path d="M114 500 L286 500 L292 562 Q252 570 210 562 L200 540 L190 562 Q148 570 108 562z" fill="{G("shorts")}"/>'
              f'<path d="M200 540 L200 512" stroke="{SHORTS_D}" stroke-width="3" opacity="0.6"/>')
    body = f'<g class="p-body"><rect x="180" y="300" width="40" height="46" rx="14" fill="{SKIN_D}"/>{shorts}{torso}</g>'
    a_r = arm("r", (112, 362), (76, 432), (50, 486), sleeve_front(112, 362, -1), hand_front(50, 486, -1))
    a_l = arm("l", (288, 362), (324, 432), (350, 486), sleeve_front(288, 362, 1), hand_front(350, 486, 1))
    return f'<g class="vw vw-front">{leg_front("r", 160, -4)}{leg_front("l", 240, 4)}{body}{a_r}{a_l}{head}</g>'


# ================================================================================================ THREE-QUARTER (turned to screen-right)
def threeq():
    hair_back = f'<path d="{fluff(190, 180, 142, 130, 150, 384, 26, 0.045)} Z" fill="{G("hair")}"/>'
    ear = (f'<ellipse cx="82" cy="238" rx="28" ry="35" fill="{G("skin")}"/><ellipse cx="88" cy="240" rx="13" ry="20" fill="{SKIN_D}" opacity="0.55"/>')
    face = f'<ellipse cx="208" cy="214" rx="126" ry="124" fill="{G("skin")}"/>'
    cheeks = ('<ellipse cx="132" cy="266" rx="36" ry="25" fill="url(#m4-blush)"/><ellipse cx="296" cy="268" rx="24" ry="20" fill="url(#m4-blush)"/>')
    nose = (f'<ellipse cx="236" cy="252" rx="17" ry="14" fill="{SKIN_D}" opacity="0.45"/><ellipse cx="232" cy="248" rx="11" ry="8" fill="{SKIN_L}" opacity="0.8"/>'
            f'<path d="M250 244 Q258 252 250 260" fill="none" stroke="{SKIN_D}" stroke-width="3" stroke-linecap="round" opacity="0.5"/>')
    brows = ('<g class="p-brows"><path d="M138 160 Q166 146 192 156" fill="none" stroke="#5b3a2a" stroke-width="6" stroke-linecap="round"/>'
             '<path d="M246 158 Q266 148 288 160" fill="none" stroke="#5b3a2a" stroke-width="6" stroke-linecap="round"/></g>')
    cap = (f'<path d="M60 226 Q46 118 108 72 Q162 36 224 44 Q298 52 330 108 Q344 146 336 202 '
           f'Q328 168 310 152 Q300 174 280 136 Q256 152 236 144 Q216 156 178 130 Q146 152 126 142 Q98 166 88 218 Q76 226 60 226z" fill="{G("hair")}"/>')
    fringe = "".join(f'<path d="M{x} {y} q{dx} {dy} {dx * 2} {dy * 2.4}" fill="none" stroke="#2c2733" stroke-width="3" stroke-linecap="round" opacity="0.7"/>'
                     for x, y, dx, dy in ((138, 106, 6, 12), (176, 86, 8, 12), (258, 84, 8, 12), (296, 108, 6, 12), (222, 72, 6, 14)))
    tuft = f'<g class="p-tuft"><path d="M194 62 Q196 24 228 6 Q220 32 236 42 Q246 16 276 10 Q258 38 264 68 Q230 52 194 62z" fill="{G("hair")}"/></g>'
    shine = '<path d="M112 108 Q150 72 198 64" fill="none" stroke="#6a6276" stroke-width="7" stroke-linecap="round" opacity="0.28"/>'
    head = (f'<g class="p-head">{hair_back}{ear}{face}{cheeks}{nose}{eye("qr", 174, 212, 31, 34, 26, 4)}{eye("ql", 266, 214, 24, 33, 22, 3)}{brows}'
            f'<g class="p-mouth">{mouths(232, 288, 0.9)}</g>{cap}{fringe}{tuft}{shine}</g>')
    torso = (f'<path d="M154 342 Q204 334 250 342 Q284 352 290 384 L286 512 Q200 530 116 512 L110 384 Q116 352 154 342z" fill="{G("shirt")}"/>'
             f'<path d="M116 504 Q200 522 286 504 L286 512 Q200 530 116 512z" fill="{SHIRT_D}" opacity="0.7"/>'
             f'<path d="M180 340 Q208 354 236 340" fill="none" stroke="{SHIRT_D}" stroke-width="7" stroke-linecap="round"/>{rocket(224, 432, 1.3, 35, 0.86)}')
    shorts = (f'<path d="M118 500 L286 500 L290 562 Q256 570 220 562 L210 540 L200 562 Q158 570 114 562z" fill="{G("shorts")}"/>'
              f'<path d="M210 540 L210 512" stroke="{SHORTS_D}" stroke-width="3" opacity="0.6"/>')
    body = f'<g class="p-body"><rect x="186" y="300" width="40" height="46" rx="14" fill="{SKIN_D}"/>{shorts}{torso}</g>'
    a_r = arm("r", (118, 364), (94, 434), (80, 488), sleeve_front(118, 364, -1), hand_front(80, 488, -1))
    a_l = arm("l", (280, 366), (302, 432), (314, 484), sleeve_front(280, 366, 1, "shirtf", "#2b7a33"), hand_front(314, 484, 1, "#c4855a", "#a46840"),
              "#c4855a", "#a46840", None)
    return (f'<g class="vw vw-3q" opacity="0">{a_l}{leg_front("l", 240, 12, "skinf", "shoef", "sockf")}{leg_front("r", 166, 10)}{body}{a_r}{head}</g>')


# ================================================================================================ SIDE (facing screen-right)
HIP, KNEE, ANKLE = (206, 540), (206, 580), (206, 610)


def leg_side(side, far):
    hx, hy = HIP
    kx, ky = KNEE
    ax, ay = ANKLE
    dx = 8 if far else 0
    sk, dk, lt = ("#c4855a", "#a46840", None) if far else (SKIN, SKIN_D, SKIN_L)
    sc = f"p-shin-{side}"
    shoe = (f'<g class="p-foot-{side}">'
            f'<path d="M{ax - 26 + dx} 632 Q{ax - 30 + dx} 604 {ax - 6 + dx} 598 Q{ax + 14 + dx} 594 {ax + 26 + dx} 610 Q{ax + 52 + dx} 614 {ax + 50 + dx} 632z" fill="{G("shoef" if far else "shoe")}"/>'
            f'<rect x="{ax - 28 + dx}" y="625" width="80" height="9" rx="4.5" fill="#fafafa"/>'
            + ("" if far else f'<path d="M{ax + 8} 607 l18 4 M{ax + 4} 615 l24 4" stroke="#fff" stroke-width="3.5" stroke-linecap="round"/>') + '</g>')
    return (f'<g class="p-leg-{side}">'
            f'{edge(hx + dx, hy, kx + dx, ky, 38, dk)}<g class="{sc}">{edge(kx + dx, ky, ax + dx, ay, 34, dk)}</g>'
            f'{fill(hx + dx, hy, kx + dx, ky, 38, sk, lt, -6)}'
            f'<g class="{sc}">{fill(kx + dx, ky, ax + dx, ay, 34, sk, lt, -5)}'
            f'<rect x="{ax - 20 + dx}" y="588" width="40" height="24" rx="9" fill="{G("sockf" if far else "sock")}"/>{shoe}</g>'
            # the shorts leg follows the thigh
            f'<rect x="{hx + dx - 27}" y="{hy - 14}" width="54" height="40" rx="14" fill="{G("shortsf" if far else "shorts")}"/>'
            f'</g>')


def side():
    head_shape = ("M190 88 C118 88 62 146 64 214 C66 270 96 312 130 328 C150 336 180 340 232 338 C262 338 286 326 294 308 "
                  "Q300 298 298 290 Q296 282 302 276 Q308 272 312 268 Q330 264 327 254 Q324 242 310 236 C316 206 316 150 286 118 C262 94 226 88 190 88 Z")
    hair = ("M306 150 C320 92 262 40 186 42 C96 44 44 122 50 214 C54 264 80 304 112 318 C122 292 134 268 150 256 "
            "C150 226 170 206 194 204 C206 204 214 214 216 230 C222 196 230 166 236 140 C254 154 284 158 306 150 Z")
    back_fluff = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{HAIR}"/>' for x, y, r in ((82, 132, 22), (72, 204, 24), (88, 272, 22)))
    ear = (f'<ellipse cx="178" cy="244" rx="25" ry="33" fill="{G("skin")}"/><ellipse cx="182" cy="246" rx="12" ry="19" fill="{SKIN_D}" opacity="0.55"/>')
    brow = '<g class="p-brows"><path d="M250 170 Q270 158 292 168" fill="none" stroke="#5b3a2a" stroke-width="6" stroke-linecap="round"/></g>'
    cheek = '<ellipse cx="250" cy="272" rx="32" ry="24" fill="url(#m4-blush)"/>'
    smile = ('<path d="M272 292 Q288 302 300 290" fill="none" stroke="#9b3b33" stroke-width="4.5" stroke-linecap="round"/>')
    opn = ('<path d="M270 288 Q286 294 301 286 Q302 312 286 314 Q272 310 270 288z" fill="#6e1d22"/><path d="M276 290 Q288 294 299 289 l0 5 Q288 298 278 295z" fill="#fff"/>'
           '<ellipse cx="287" cy="307" rx="8" ry="4" fill="#ff7d86"/>')
    o = '<ellipse cx="290" cy="298" rx="9" ry="13" fill="#6e1d22"/><ellipse cx="290" cy="304" rx="6" ry="4" fill="#ff7d86"/>'
    wide = ('<path d="M264 284 Q284 292 302 282 Q304 318 284 320 Q266 314 264 284z" fill="#6e1d22"/><path d="M270 287 Q286 293 300 286 l0 6 Q286 298 272 293z" fill="#fff"/>'
            '<ellipse cx="285" cy="311" rx="10" ry="5" fill="#ff7d86"/>')
    mouth = (f'<g class="p-mouth"><g class="p-m-smile">{smile}</g><g class="p-m-open" opacity="0">{opn}</g>'
             f'<g class="p-m-o" opacity="0">{o}</g><g class="p-m-wide" opacity="0">{wide}</g></g>')
    tuft = f'<g class="p-tuft"><path d="M196 60 Q200 22 234 6 Q226 32 242 42 Q254 18 284 14 Q266 40 270 70 Q234 50 196 60z" fill="{G("hair")}"/></g>'
    shine = '<path d="M96 116 Q130 74 184 62" fill="none" stroke="#6a6276" stroke-width="7" stroke-linecap="round" opacity="0.28"/>'
    head = (f'<g transform="translate(14 0)"><g class="p-head">{back_fluff}<path d="{head_shape}" fill="{G("skin")}"/>{cheek}{eye("s", 272, 214, 20, 32, 21, 5)}{brow}{mouth}'
            f'<path d="{hair}" fill="{G("hair")}"/>{ear}{tuft}{shine}</g></g>')
    torso = (f'<path d="M150 346 Q200 334 244 346 C274 362 294 416 288 468 L280 512 Q212 528 148 512 L140 420 C138 384 142 360 150 346z" fill="{G("shirt")}"/>'
             f'<path d="M148 504 Q212 520 280 504 L280 512 Q212 528 148 512z" fill="{SHIRT_D}" opacity="0.7"/>')
    pelvis = f'<path d="M146 500 L282 500 L284 546 Q214 562 144 546z" fill="{G("shorts")}"/>'
    body = f'<g class="p-body"><rect x="184" y="300" width="52" height="50" rx="16" fill="{SKIN_D}"/>{pelvis}{torso}</g>'

    def sl(far):
        g_, hem = ("shirtf", "#2b7a33") if far else ("shirt", SHIRT_D)
        return (f'<path d="M176 358 Q206 338 238 358 L236 408 Q206 422 178 408z" fill="{G(g_)}"/>'
                f'<path d="M178 408 Q206 422 236 408" fill="none" stroke="{hem}" stroke-width="6" stroke-linecap="round"/>')
    a_near = arm("r", (206, 374), (210, 436), (216, 490), sl(False), hand_side(216, 490))
    a_far = arm("l", (212, 374), (216, 436), (222, 490), sl(True), hand_side(222, 490, "#c4855a", "#a46840"), "#c4855a", "#a46840", None)
    return (f'<g class="vw vw-side" opacity="0">{a_far}{leg_side("l", True)}{leg_side("r", False)}{body}{head}{a_near}</g>')


# ================================================================================================ BACK
def back():
    ears = "".join(f'<ellipse cx="{x}" cy="240" rx="26" ry="33" fill="{G("skin")}"/>' for x in (70, 330))
    face = f'<ellipse cx="200" cy="214" rx="128" ry="124" fill="{G("skin")}"/>'
    hair = (f'<path d="{fluff(200, 184, 136, 132, 0, 360, 28, 0.05)} Z" fill="{G("hair")}"/>'
            f'<path d="M92 268 Q200 340 308 268 Q296 322 200 326 Q104 322 92 268z" fill="{G("hair")}"/>')
    swirl = ('<path d="M150 96 Q200 70 250 96" fill="none" stroke="#6a6276" stroke-width="7" stroke-linecap="round" opacity="0.28"/>'
             '<path d="M200 120 q-22 30 -6 62 M228 132 q10 30 -4 56 M170 136 q-10 26 2 50" fill="none" stroke="#2c2733" stroke-width="3" stroke-linecap="round" opacity="0.7"/>')
    tuft = f'<g class="p-tuft"><path d="M180 58 Q182 22 212 6 Q206 30 220 40 Q230 16 258 10 Q242 36 248 64 Q216 50 180 58z" fill="{G("hair")}"/></g>'
    head = f'<g class="p-head">{ears}{face}{hair}{swirl}{tuft}</g>'
    torso = (f'<path d="M150 342 Q200 334 250 342 Q290 352 296 384 L290 512 Q200 530 110 512 L104 384 Q110 352 150 342z" fill="{G("shirt")}"/>'
             f'<path d="M110 504 Q200 522 290 504 L290 512 Q200 530 110 512z" fill="{SHIRT_D}" opacity="0.7"/>'
             f'<path d="M172 342 Q200 350 228 342" fill="none" stroke="{SHIRT_D}" stroke-width="7" stroke-linecap="round"/>')
    shorts = (f'<path d="M114 500 L286 500 L292 562 Q252 570 210 562 L200 540 L190 562 Q148 570 108 562z" fill="{G("shorts")}"/>'
              f'<path d="M200 540 L200 506" stroke="{SHORTS_D}" stroke-width="3" opacity="0.6"/>')
    body = f'<g class="p-body"><rect x="180" y="300" width="40" height="46" rx="14" fill="{SKIN_D}"/>{shorts}{torso}</g>'
    # seen from behind, Mo's right arm is on screen-right
    a_r = arm("r", (288, 362), (324, 432), (350, 486), sleeve_front(288, 362, 1), hand_front(350, 486, -1))
    a_l = arm("l", (112, 362), (76, 432), (50, 486), sleeve_front(112, 362, -1), hand_front(50, 486, 1))
    return f'<g class="vw vw-back" opacity="0">{leg_front("r", 240, 4, back=True)}{leg_front("l", 160, -4, back=True)}{body}{a_r}{a_l}{head}</g>'


def svg():
    shadow = '<ellipse class="p-shadow" cx="200" cy="630" rx="120" ry="14" fill="url(#m4-shade)"/>'
    return (f'<svg class="mo4" viewBox="0 0 400 640" xmlns="http://www.w3.org/2000/svg" overflow="visible">'
            f'<defs>{defs()}</defs>{shadow}<g class="p-all">{front()}{threeq()}{side()}{back()}</g></svg>')


PIV = {
    "front": {"head": (200, 318), "tuft": (216, 60), "body": (200, 520), "arm-r": (112, 362), "fore-r": (76, 432), "arm-l": (288, 362),
              "fore-l": (324, 432), "leg-r": (160, 548), "leg-l": (240, 548)},
    "3q": {"head": (206, 318), "tuft": (230, 58), "body": (204, 520), "arm-r": (118, 364), "fore-r": (94, 434), "arm-l": (280, 366),
           "fore-l": (302, 432), "leg-r": (166, 548), "leg-l": (240, 548)},
    "side": {"head": (198, 322), "tuft": (236, 56), "body": (212, 520), "arm-r": (206, 374), "fore-r": (210, 436), "arm-l": (212, 374),
             "fore-l": (216, 436), "leg-r": HIP, "shin-r": KNEE, "foot-r": ANKLE, "leg-l": (HIP[0] + 8, HIP[1]), "shin-l": (KNEE[0] + 8, KNEE[1]),
             "foot-l": (ANKLE[0] + 8, ANKLE[1])},
    "back": {"head": (200, 318), "tuft": (216, 56), "body": (200, 520), "arm-r": (288, 362), "fore-r": (324, 432), "arm-l": (112, 362),
             "fore-l": (76, 432), "leg-r": (240, 548), "leg-l": (160, 548)},
}
LEG_LEN = ANKLE[1] - HIP[1]   # hip -> ankle, for planted feet in the walk cycle
VIEWS = ("front", "3q", "side", "back")
