"""Mo in the clean outlined 2D style (character/2d-style/mo-4views.jpg): four rigged views in one SVG.

viewBox 0 0 400 640 per view, feet at y=632. Each view is <g class="mo-v-<view>">; one is shown at a time.
Rig classes per view, prefix cm-<view>-: head, arm-<s>, fore-<s>, leg-<s>, pupils, lid, m-smile, m-open
  front/3q/back: s = r | l (Mo's own right / left)      side (facing right): s = n (near) | f (far)
Arms have no visible elbow joint: both outlines are drawn under both fills (the forearm outline and fill share
the forearm class, so they rotate together).
"""

INK = "#2b1d1a"
SKIN, SKIN_D = "#e3a47c", "#c98763"
HAIR, HAIR_L = "#161214", "#3d353b"
SHIRT, SHIRT_D = "#4caf50", "#3e9443"
SHORTS = "#2f3f7a"
SOCK, SOCK_D = "#ffffff", "#e6e6e6"
SHOE, SHOE_D = "#f27a4c", "#d9643a"
W = 5


def S(fill, w=W):
    return f'fill="{fill}" stroke="{INK}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"'


def rocket(x, y, s, a=30):
    return (f'<g transform="translate({x} {y}) rotate({a}) scale({s})" fill="#fff">'
            f'<path d="M0 -30 Q13 -14 11 10 L-11 10 Q-13 -14 0 -30z"/><path d="M-11 0 L-22 16 L-11 12z M11 0 L22 16 L11 12z"/>'
            f'<path d="M-6 13 Q0 28 6 13z"/><circle cx="0" cy="-8" r="5" fill="{SHIRT}"/></g>')


def hand(x, y, a, s=1.15, mirror=False, col=SKIN):
    m = -1 if mirror else 1
    return (f'<g transform="translate({x} {y}) rotate({a}) scale({s * m} {s})">'
            f'<path d="M-13 -6 Q-16 18 -6 26 Q4 32 12 24 Q17 12 14 -6 Q0 -12 -13 -6z" {S(col, 4)}/>'
            f'<path d="M12 0 Q24 6 20 16 Q15 16 12 10" {S(col, 4)}/>'
            f'<path d="M-6 20 v6 M1 22 v7" stroke="{INK}" stroke-width="2.5" stroke-linecap="round" opacity="0.6"/></g>')


_eid = [0]


def eye(cx, cy, r, pid, look=0, lid_skin=SKIN):
    _eid[0] += 1
    clip = f"cmeye{_eid[0]}"
    ry = r * 1.12
    return (f'<g><clipPath id="{clip}"><ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{ry:.1f}"/></clipPath>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{ry:.1f}" fill="#fff"/>'
            f'<g clip-path="url(#{clip})"><g class="{pid}-pupils">'
            f'<circle cx="{cx + look}" cy="{cy + 2}" r="{r * 0.93:.1f}" fill="#6b3a1c"/>'
            f'<circle cx="{cx + look}" cy="{cy + 3}" r="{r * 0.55:.1f}" fill="#1a0e08"/>'
            f'<circle cx="{cx + look + r * 0.3:.1f}" cy="{cy - r * 0.3:.1f}" r="{r * 0.27:.1f}" fill="#fff"/>'
            f'<circle cx="{cx + look - r * 0.3:.1f}" cy="{cy + r * 0.38:.1f}" r="{r * 0.11:.1f}" fill="#fff"/></g>'
            f'<rect class="{pid}-lid" x="{cx - r - 3}" y="{cy - ry - 3:.1f}" width="{2 * r + 6}" height="{2 * ry + 6:.1f}" fill="{lid_skin}" '
            f'transform="matrix(1 0 0 0.001 0 {(cy - ry - 3) * 0.999:.2f})"/></g>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{ry:.1f}" fill="none" stroke="{INK}" stroke-width="3"/>'
            f'<path d="M{cx - r - 2} {cy - r * 0.15:.1f} Q{cx} {cy - r * 1.5:.1f} {cx + r + 2} {cy - r * 0.15:.1f}" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/></g>')


def mouths(pid, cx, cy, w=22):
    smile = f'<path d="M{cx - w} {cy} Q{cx} {cy + w * 0.75:.0f} {cx + w} {cy}" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
    opn = (f'<path d="M{cx - w} {cy - 2} Q{cx} {cy + 2} {cx + w} {cy - 2} Q{cx + w * 0.8:.0f} {cy + w * 1.2:.0f} {cx} {cy + w * 1.25:.0f} '
           f'Q{cx - w * 0.8:.0f} {cy + w * 1.2:.0f} {cx - w} {cy - 2}z" {S("#7a2228", 4)}/>'
           f'<ellipse cx="{cx}" cy="{cy + w * 0.85:.0f}" rx="{w * 0.5:.0f}" ry="{w * 0.25:.0f}" fill="#ff8a90"/>')
    return f'<g class="{pid}-m-smile">{smile}</g><g class="{pid}-m-open" opacity="0">{opn}</g>'


def arm(p, s, sx, sy, ex, ey, hx, hy, sg, col=SKIN, sleeve=SHIRT, hand_a=None, mirror=False, aw=26, fw=24, mitten=False):
    fc = f"{p}-fore-{s}"
    ha = -sg * 25 if hand_a is None else hand_a
    hnd = (f'<g transform="translate({hx} {hy}) scale(1.15)"><path d="M-12 -6 Q-15 18 -4 26 Q8 30 13 18 Q16 6 12 -6 Q0 -12 -12 -6z" {S(col, 4)}/></g>'
           if mitten else hand(hx, hy, ha, 1.15, mirror, col))
    sl = (f'<path d="M{sx - sg * 26} {sy - 20} Q{sx + sg * 24} {sy - 26} {sx + sg * 38} {sy + 28} L{sx + sg * 4} {sy + 44} '
          f'Q{sx - sg * 14} {sy + 16} {sx - sg * 26} {sy - 20}z" {S(sleeve)}/>') if sg else \
         (f'<path d="M{sx - 26} {sy - 24} Q{sx + 4} {sy - 34} {sx + 26} {sy - 18} L{sx + 22} {sy + 34} Q{sx} {sy + 42} {sx - 22} {sy + 34}z" {S(sleeve)}/>')
    return (f'<g class="{p}-arm-{s}">'
            f'<path d="M{sx} {sy} L{ex} {ey}" stroke="{INK}" stroke-width="{aw + 10}" stroke-linecap="round"/>'
            f'<g class="{fc}"><path d="M{ex} {ey} L{hx} {hy}" stroke="{INK}" stroke-width="{fw + 10}" stroke-linecap="round"/></g>'
            f'<path d="M{sx} {sy} L{ex} {ey}" stroke="{col}" stroke-width="{aw}" stroke-linecap="round"/>'
            f'<g class="{fc}"><path d="M{ex} {ey} L{hx} {hy}" stroke="{col}" stroke-width="{fw}" stroke-linecap="round"/>{hnd}</g>'
            f'{sl}</g>')


def leg(p, s, x, col=SKIN, sock=SOCK, shoe=SHOE, toe=0, stripes=True):
    """toe: 0 = front view shoe, +1 = side view pointing right"""
    if toe:
        sh = f'<path d="M{x - 22} 632 Q{x - 24} 600 {x} 598 Q{x + 44} 600 {x + 52} 624 L{x + 52} 632z" {S(shoe)}/>'
        st = f'<path d="M{x + 2} 610 l22 0 M{x} 619 l30 0" stroke="#fff" stroke-width="4" stroke-linecap="round"/>' if stripes else ""
    else:
        sh = f'<path d="M{x - 30} 632 Q{x - 33} 600 {x} 598 Q{x + 33} 600 {x + 30} 632z" {S(shoe)}/>'
        st = f'<path d="M{x - 12} 609 l22 -2 M{x - 14} 618 l26 -2" stroke="#fff" stroke-width="4" stroke-linecap="round"/>' if stripes else ""
    return (f'<g class="{p}-leg-{s}"><rect x="{x - 18}" y="530" width="36" height="68" {S(col)}/>'
            f'<rect x="{x - 19}" y="578" width="38" height="24" rx="6" {S(sock)}/>{sh}{st}</g>')


SHORTS_PATH = "M116 490 L284 490 L290 552 Q252 560 210 552 L200 528 L190 552 Q148 560 110 552z"
TORSO_PATH = "M150 352 Q200 342 250 352 Q284 362 288 392 L282 498 Q200 512 118 498 L112 392 Q116 362 150 352z"
FACE_PATH = "M84 222 Q80 120 200 104 Q320 120 316 222 Q316 330 200 338 Q84 330 84 222z"
TUFT = "M{a} 72 Q{b} 34 {c} 16 Q{d} 44 {e} 52 Q{f} 24 {g} 16 Q{h} 46 {i} 74z"


def tuft(dx=0):
    xs = [170, 172, 198, 196, 212, 220, 248, 234, 242]
    return TUFT.format(**{k: v + dx for k, v in zip("abcdefghi", xs)})


# ------------------------------------------------------------------------------------------------ FRONT
def front():
    p = "cm-front"
    body = (f'<g class="{p}-body"><path d="{TORSO_PATH}" {S(SHIRT)}/>{rocket(214, 430, 1.5, 32)}'
            f'<path d="{SHORTS_PATH}" {S(SHORTS)}/></g>')
    head = (f'<g class="{p}-head">'
            f'<ellipse cx="78" cy="222" rx="24" ry="30" {S(SKIN)}/><ellipse cx="322" cy="222" rx="24" ry="30" {S(SKIN)}/>'
            f'<path d="{FACE_PATH}" {S(SKIN)}/>'
            # full rounded hair with a fringe sweeping to Mo's right (screen left)
            f'<path d="M76 228 Q58 104 140 66 Q200 40 268 64 Q344 100 326 228 Q316 182 300 160 Q288 176 270 168 Q256 148 236 144 '
            f'Q212 176 168 174 Q194 158 200 136 Q168 166 130 164 Q110 168 98 182 Q84 198 76 228z" {S(HAIR)}/>'
            f'<path d="{tuft()}" {S(HAIR)}/>'
            f'<path d="M118 102 Q150 80 188 76" fill="none" stroke="{HAIR_L}" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="M150 192 Q170 182 190 190 M212 190 Q232 182 252 192" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
            f'{eye(166, 234, 27, p)}{eye(236, 234, 27, p)}'
            f'<path d="M194 266 Q201 276 209 268" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
            f'<ellipse cx="126" cy="280" rx="20" ry="12" fill="#f08a7a" opacity="0.35"/><ellipse cx="276" cy="280" rx="20" ry="12" fill="#f08a7a" opacity="0.35"/>'
            f'{mouths(p, 201, 294, 22)}</g>')
    return (f'<g class="mo-v-front">{leg(p, "r", 162)}{leg(p, "l", 238)}{body}'
            f'{arm(p, "r", 118, 372, 88, 438, 62, 490, -1)}{arm(p, "l", 282, 372, 312, 438, 338, 490, 1, mirror=True)}{head}</g>')


# ------------------------------------------------------------------------------------------------ THREE-QUARTER (turned to screen right)
def threeq():
    p = "cm-3q"
    body = (f'<g class="{p}-body"><path d="M146 352 Q200 342 248 352 Q278 364 280 394 L276 498 Q200 512 124 498 L120 394 Q122 362 146 352z" {S(SHIRT)}/>'
            f'{rocket(238, 430, 1.35, 32)}'
            f'<path d="M122 490 L278 490 L284 552 Q246 560 214 552 L206 528 L196 552 Q156 560 116 552z" {S(SHORTS)}/></g>')
    head = (f'<g class="{p}-head">'
            f'<ellipse cx="98" cy="226" rx="24" ry="30" {S(SKIN)}/>'
            f'<path d="M96 222 Q92 120 204 104 Q318 116 322 226 Q322 334 206 338 Q100 330 96 222z" {S(SKIN)}/>'
            f'<path d="M86 232 Q70 112 152 70 Q216 44 282 74 Q344 110 328 212 Q316 174 298 158 Q282 174 264 166 Q252 150 234 148 '
            f'Q216 178 182 178 Q202 162 206 142 Q178 170 142 170 Q120 178 106 196 Q92 210 86 232z" {S(HAIR)}/>'
            f'<path d="{tuft(10)}" {S(HAIR)}/>'
            f'<path d="M130 102 Q164 80 204 76" fill="none" stroke="{HAIR_L}" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="M176 194 Q196 184 216 192 M240 194 Q256 186 272 194" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
            f'{eye(198, 236, 26, p, 5)}{eye(264, 238, 22, p, 5)}'
            f'<path d="M270 262 Q284 272 272 280" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
            f'<ellipse cx="156" cy="282" rx="20" ry="12" fill="#f08a7a" opacity="0.35"/><ellipse cx="292" cy="288" rx="14" ry="10" fill="#f08a7a" opacity="0.3"/>'
            f'{mouths(p, 248, 298, 20)}</g>')
    return (f'<g class="mo-v-3q" opacity="0">{leg(p, "l", 250, SKIN_D, SOCK_D, SHOE_D)}'
            f'{arm(p, "l", 268, 372, 288, 438, 304, 490, 1, SKIN_D, SHIRT_D, mirror=True)}'
            f'{leg(p, "r", 168)}{body}{arm(p, "r", 128, 372, 112, 438, 96, 490, -1)}{head}</g>')


# ------------------------------------------------------------------------------------------------ SIDE (facing right)
def side():
    p = "cm-side"
    body = (f'<g class="{p}-body"><path d="M150 356 Q196 344 238 356 Q262 380 262 420 L258 500 Q200 512 146 500 L140 420 Q140 380 150 356z" {S(SHIRT)}/>'
            f'<path d="M146 492 L258 492 L262 554 L142 554z" {S(SHORTS)}/></g>')
    head = (f'<g class="{p}-head">'
            f'<path d="M96 210 Q92 112 196 100 Q290 104 306 196 Q314 236 300 262 L318 268 Q322 280 304 284 Q300 330 210 338 Q118 336 102 270 Q92 240 96 210z" {S(SKIN)}/>'
            f'<path d="M88 238 Q74 112 176 80 Q264 60 304 130 Q318 162 302 188 Q292 168 272 162 Q260 178 238 170 Q224 156 208 162 '
            f'Q198 178 184 184 Q178 238 162 270 Q142 306 112 308 Q86 282 88 238z" {S(HAIR)}/>'
            f'<path d="{tuft(-12)}" {S(HAIR)} transform="translate(0 16)"/>'
            f'<path d="M120 112 Q160 88 206 86" fill="none" stroke="{HAIR_L}" stroke-width="6" stroke-linecap="round"/>'
            f'<ellipse cx="180" cy="242" rx="22" ry="30" {S(SKIN)}/><path d="M174 230 Q186 242 174 256" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>'
            f'<path d="M248 196 Q262 190 276 196" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
            f'{eye(264, 234, 22, p, 6)}'
            f'<ellipse cx="236" cy="290" rx="16" ry="10" fill="#f08a7a" opacity="0.35"/>'
            f'{mouths(p, 282, 300, 14)}</g>')
    return (f'<g class="mo-v-side" opacity="0">{leg(p, "f", 212, SKIN_D, SOCK_D, SHOE_D, toe=1, stripes=False)}'
            f'{arm(p, "f", 196, 380, 200, 438, 204, 492, 0, SKIN_D, SHIRT_D, mitten=True)}'
            f'{body}{leg(p, "n", 186, toe=1)}{head}{arm(p, "n", 196, 380, 200, 438, 204, 492, 0, mitten=True)}</g>')


# ------------------------------------------------------------------------------------------------ BACK
def back():
    p = "cm-back"
    body = (f'<g class="{p}-body"><path d="{TORSO_PATH}" {S(SHIRT)}/><path d="{SHORTS_PATH}" {S(SHORTS)}/></g>')
    head = (f'<g class="{p}-head"><ellipse cx="78" cy="228" rx="24" ry="30" {S(SKIN)}/><ellipse cx="322" cy="228" rx="24" ry="30" {S(SKIN)}/>'
            f'<path d="{FACE_PATH}" {S(SKIN)}/>'
            f'<path d="M80 232 Q66 108 140 72 Q200 46 262 70 Q336 104 320 232 Q312 302 260 322 Q200 336 140 322 Q88 302 80 232z" {S(HAIR)}/>'
            f'<path d="{tuft()}" {S(HAIR)}/><path d="M150 110 Q200 96 250 110" fill="none" stroke="{HAIR_L}" stroke-width="6" stroke-linecap="round"/></g>')
    return (f'<g class="mo-v-back" opacity="0">{leg(p, "r", 238, stripes=False)}{leg(p, "l", 162, stripes=False)}{body}'
            f'{arm(p, "r", 282, 372, 312, 438, 338, 490, 1, mirror=True)}{arm(p, "l", 118, 372, 88, 438, 62, 490, -1)}{head}</g>')


def svg():
    _eid[0] = 0
    return (f'<svg class="celmo" viewBox="0 0 400 640" xmlns="http://www.w3.org/2000/svg" overflow="visible">'
            f'<ellipse cx="200" cy="634" rx="110" ry="12" fill="#000" opacity="0.12"/>{front()}{threeq()}{side()}{back()}</svg>')


PIV = {
    "front": {"arm-r": (118, 372), "fore-r": (88, 438), "arm-l": (282, 372), "fore-l": (312, 438), "leg-r": (162, 534), "leg-l": (238, 534), "head": (200, 336)},
    "3q": {"arm-r": (128, 372), "fore-r": (112, 438), "arm-l": (268, 372), "fore-l": (288, 438), "leg-r": (168, 534), "leg-l": (250, 534), "head": (206, 336)},
    "side": {"arm-n": (196, 380), "fore-n": (200, 438), "arm-f": (196, 380), "fore-f": (200, 438), "leg-n": (186, 534), "leg-f": (212, 534), "head": (200, 336)},
    "back": {"arm-r": (282, 372), "fore-r": (312, 438), "arm-l": (118, 372), "fore-l": (88, 438), "leg-r": (238, 534), "leg-l": (162, 534), "head": (200, 336)},
}
