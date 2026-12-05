"""Drawing toolkit for four-view characters in the soft style (shared by zara4, mom4, dad4, grandpa4).

Same rig conventions as mo4.py: views <g class="vw vw-<view>">, parts p-head, p-tuft, p-body, p-skirt, p-arm-r/l,
p-fore-r/l, p-leg-r/l (side view: p-leg-x > p-shin-x > p-foot-x), p-lid, p-pupils, p-brows, p-m-smile/open/o/wide.
Every character has its own gradient id prefix, so several characters can share one page.
"""
import math


# where the face colour sits on the skin gradient (0 = light stop, 1 = mid, 2 = dark) at the outer and inner
# edge of each eye, measured from renders with the eyes shut (the face shading runs across the eyes)
LID_TONES = {"l": (0.78, 0.5), "r": (0.6, 1.27)}


def _tone(g, s):
    a, b, c = ([int(x[i:i + 2], 16) for i in (1, 3, 5)] for x in g)
    p, q, f = (a, b, s) if s <= 1 else (b, c, s - 1)
    return "#" + "".join(f"{round(p[i] + (q[i] - p[i]) * f):02x}" for i in range(3))


def _lid_table():
    import json, os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lid_tones.json")
    return json.load(open(p)) if os.path.exists(p) else {}


LID_TABLE = _lid_table()


def lid_paint(grads, lid, fallback, cx, cy, rx, ry, gid, pfx="", tones=None):
    """(markup, fill) for a closing eyelid: a linear gradient that matches the face round the eye, so a shut eye
    is just the curve (a lid with its own radial gradient shows as a shaded ball over the eye).
    lid_tones.json holds the face colour round each front eye measured from renders (direction it darkens,
    colour on the near and far edge); without an entry the lid runs across the skin gradient's stops."""
    side = "l" if cx < 200 else "r"
    e = LID_TABLE.get(pfx, {}).get(side)
    if e:
        ux, uy, c0, c1 = e
        r = max(rx, ry)
        return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{cx - ux * r:.1f}" y1="{cy - uy * r:.1f}" '
                f'x2="{cx + ux * r:.1f}" y2="{cy + uy * r:.1f}"><stop offset="0" stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/></linearGradient>',
                f"url(#{gid})")
    g = grads.get(lid)
    if not g:
        return "", fallback
    t = (tones or LID_TONES)[side]
    return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{cx - rx}" y1="0" x2="{cx + rx}" y2="0">'
            f'<stop offset="0" stop-color="{_tone(g, t[0])}"/><stop offset="1" stop-color="{_tone(g, t[1])}"/></linearGradient>',
            f"url(#{gid})")


def lid_svg(cx, cy, rx, ry, paint, fill, cid):
    """eyelid, closed by scaling it down from the top; a closed-eye curve rides on its lower part. It sits on top
    of the eye with its own clip a little larger than the eye, so no white rim shows round a closed eye."""
    return (paint + f'<clipPath id="{cid}"><ellipse cx="{cx}" cy="{cy}" rx="{rx + 2.5}" ry="{ry + 2.5}"/></clipPath><g clip-path="url(#{cid})">'
            f'<g class="p-lid" transform="matrix(1 0 0 0.001 0 {(cy - ry - 4) * 0.999:.2f})">'
            f'<rect x="{cx - rx - 4}" y="{cy - ry - 4}" width="{2 * rx + 8}" height="{2 * ry + 8}" fill="{fill}"/>'
            f'<path d="M{cx - rx * 0.78:.1f} {cy + ry * 0.1:.1f} Q{cx} {cy + ry * 0.7:.1f} {cx + rx * 0.78:.1f} {cy + ry * 0.1:.1f}" '
            f'fill="none" stroke="#2b1a14" stroke-width="3.4" stroke-linecap="round"/></g></g>')


class Kit:
    def __init__(self, pfx, pal, grads):
        """pal: SKIN, SKIN_D, SKIN_L, SKINF, SKINF_D (far-side skin) ...; grads: name -> (light, mid, dark)"""
        self.p, self.pal, self.grads = pfx, pal, grads
        self.uid = 0

    def G(self, k):
        return f"url(#{self.p}-{k})"

    def defs(self, extra=""):
        out = []
        for k, (a, b, c) in self.grads.items():
            out.append(f'<radialGradient id="{self.p}-{k}" cx="40%" cy="32%" r="75%"><stop offset="0" stop-color="{a}"/>'
                       f'<stop offset="0.55" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></radialGradient>')
        out.append(f'<radialGradient id="{self.p}-blush" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ff6f6f" stop-opacity="0.45"/>'
                   f'<stop offset="1" stop-color="#ff6f6f" stop-opacity="0"/></radialGradient>'
                   f'<radialGradient id="{self.p}-shade" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#000" stop-opacity="0.28"/>'
                   f'<stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>')
        return "".join(out) + extra

    # ------------------------------------------------------------------ face
    def eye(self, cx, cy, rx=31, ry=34, ir=26, look=0, lid="skin", lash=False):
        self.uid += 1
        u = f"{self.p}-ec{self.uid}"
        G = self.G
        lashes = ""
        if lash:   # little upper lashes at the outer corner
            lashes = (f'<path d="M{cx + rx - 4} {cy - ry * 0.6:.0f} l10 -8 M{cx + rx - 10} {cy - ry * 0.78:.0f} l8 -10" stroke="#2b1a14" stroke-width="3" stroke-linecap="round"/>')
        return (f'<g class="p-eye"><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{G("sclera")}"/>'
                f'<clipPath id="{u}"><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/></clipPath>'
                f'<g clip-path="url(#{u})"><g class="p-pupils">'
                f'<circle cx="{cx + look}" cy="{cy + 3}" r="{ir}" fill="{G("iris")}"/>'
                f'<circle cx="{cx + look}" cy="{cy + 3}" r="{ir}" fill="none" stroke="#2a150a" stroke-width="2.5" opacity="0.7"/>'
                f'<circle cx="{cx + look}" cy="{cy + 4}" r="{ir * 0.5:.1f}" fill="#130a06"/>'
                f'<ellipse cx="{cx + look + ir * 0.35:.1f}" cy="{cy - ir * 0.35:.1f}" rx="{ir * 0.35:.1f}" ry="{ir * 0.31:.1f}" fill="#fff"/>'
                f'<circle cx="{cx + look - ir * 0.35:.1f}" cy="{cy + ir * 0.5:.1f}" r="{ir * 0.14:.1f}" fill="#fff" opacity="0.9"/></g>'
                f'<ellipse cx="{cx}" cy="{cy - ry - 4}" rx="{rx + 4}" ry="{ry * 0.47:.0f}" fill="#000" opacity="0.12"/>'
                '</g>' + lid_svg(cx, cy, rx, ry, *lid_paint(self.grads, lid, G(lid), cx, cy, rx, ry, u + "g", self.p, getattr(self, "lid_tones", None)), u + "l") +
                f'<path class="p-lash" d="M{cx - rx + 2} {cy - ry * 0.55:.1f} Q{cx} {cy - ry - 7} {cx + rx - 2} {cy - ry * 0.55:.1f}" fill="none" stroke="#2b1a14" stroke-width="3.2" stroke-linecap="round" opacity="0.85"/>'
                f'{lashes}</g>')

    @staticmethod
    def mouths(cx, cy, s=1.0, lip=None):
        def n(v):
            return f"{v:.1f}"
        w = 26 * s
        lipc = lip or "#9b3b33"
        smile = (f'<path d="M{n(cx - w)} {n(cy - 4 * s)} Q{cx} {n(cy + 16 * s)} {n(cx + w)} {n(cy - 4 * s)}" fill="none" stroke="{lipc}" stroke-width="{4.5 * min(1, s * 1.2):.1f}" stroke-linecap="round"/>'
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
        return (f'<g class="p-mouth"><g class="p-m-smile">{smile}</g><g class="p-m-open" opacity="0">{opn}</g>'
                f'<g class="p-m-o" opacity="0">{o}</g><g class="p-m-wide" opacity="0">{wide}</g></g>')

    @staticmethod
    def mouths_side(x, y, s=1.0, lip="#9b3b33"):
        """profile mouths facing right; (x, y) = front corner of the lips"""
        def P(pts):
            return " ".join(f"{x + a * s:.1f} {y + b * s:.1f}" if isinstance(a, (int, float)) else a for a, b in pts)
        smile = f'<path d="M{x - 28 * s:.1f} {y + 2 * s:.1f} Q{x - 12 * s:.1f} {y + 12 * s:.1f} {x:.1f} {y:.1f}" fill="none" stroke="{lip}" stroke-width="4.5" stroke-linecap="round"/>'
        opn = (f'<path d="M{x - 30 * s:.1f} {y - 2 * s:.1f} Q{x - 14 * s:.1f} {y + 4 * s:.1f} {x + 1 * s:.1f} {y - 4 * s:.1f} Q{x + 2 * s:.1f} {y + 22 * s:.1f} {x - 14 * s:.1f} {y + 24 * s:.1f} '
               f'Q{x - 28 * s:.1f} {y + 20 * s:.1f} {x - 30 * s:.1f} {y - 2 * s:.1f}z" fill="#6e1d22"/>'
               f'<ellipse cx="{x - 13 * s:.1f}" cy="{y + 17 * s:.1f}" rx="{8 * s:.1f}" ry="{4 * s:.1f}" fill="#ff7d86"/>')
        o = f'<ellipse cx="{x - 10 * s:.1f}" cy="{y + 8 * s:.1f}" rx="{9 * s:.1f}" ry="{13 * s:.1f}" fill="#6e1d22"/>'
        wide = (f'<path d="M{x - 34 * s:.1f} {y - 4 * s:.1f} Q{x - 16 * s:.1f} {y + 4 * s:.1f} {x + 2 * s:.1f} {y - 6 * s:.1f} Q{x + 4 * s:.1f} {y + 30 * s:.1f} {x - 16 * s:.1f} {y + 32 * s:.1f} '
                f'Q{x - 32 * s:.1f} {y + 26 * s:.1f} {x - 34 * s:.1f} {y - 4 * s:.1f}z" fill="#6e1d22"/>'
                f'<ellipse cx="{x - 15 * s:.1f}" cy="{y + 23 * s:.1f}" rx="{10 * s:.1f}" ry="{5 * s:.1f}" fill="#ff7d86"/>')
        return (f'<g class="p-mouth"><g class="p-m-smile">{smile}</g><g class="p-m-open" opacity="0">{opn}</g>'
                f'<g class="p-m-o" opacity="0">{o}</g><g class="p-m-wide" opacity="0">{wide}</g></g>')

    # ------------------------------------------------------------------ limbs
    @staticmethod
    def edge(x0, y0, x1, y1, w, dark):
        return f'<path d="M{x0} {y0} L{x1} {y1}" stroke="{dark}" stroke-width="{w + 3}" stroke-linecap="round"/>'

    @staticmethod
    def fill(x0, y0, x1, y1, w, col, light=None, off=-4):
        out = f'<path d="M{x0} {y0} L{x1} {y1}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
        if light:
            out += f'<path d="M{x0 + off} {y0} L{x1 + off} {y1}" stroke="{light}" stroke-width="{w * 0.3:.0f}" stroke-linecap="round" opacity="0.55"/>'
        return out

    @staticmethod
    def hand_front(hx, hy, sg, col, dark, s=1.0):
        return (f'<g transform="translate({hx} {hy}) rotate({-sg * 28}) scale({s})">'
                f'<path d="M-15 -4 Q-17 22 -6 30 Q4 36 13 28 Q19 16 16 -4 Q0 -12 -15 -4z" fill="{col}" stroke="{dark}" stroke-width="2"/>'
                f'<path d="M{-sg * 14} 0 Q{-sg * 26} 8 {-sg * 20} 18 Q{-sg * 14} 16 {-sg * 11} 10" fill="{col}" stroke="{dark}" stroke-width="2"/>'
                f'<path d="M-6 22 v6 M1 24 v7 M8 22 v6" stroke="{dark}" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/></g>')

    @staticmethod
    def hand_side(hx, hy, col, dark, s=1.0):
        return (f'<g transform="translate({hx} {hy}) rotate(-6) scale({s})">'
                f'<path d="M-14 -6 Q-17 20 -7 30 Q5 36 13 27 Q18 14 15 -6 Q0 -12 -14 -6z" fill="{col}" stroke="{dark}" stroke-width="2"/>'
                f'<path d="M11 0 Q24 6 21 18 Q15 18 11 11" fill="{col}" stroke="{dark}" stroke-width="2"/>'
                f'<path d="M-6 22 v6 M1 24 v7" stroke="{dark}" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/></g>')

    def arm(self, side, S, E, Hd, sleeve, hand, far=False, w1=27, w2=25):
        pal = self.pal
        col, dark, light = (pal["SKINF"], pal["SKINF_D"], None) if far else (pal["SKIN"], pal["SKIN_D"], pal["SKIN_L"])
        (sx, sy), (ex, ey), (hx, hy) = S, E, Hd
        fc = f"p-fore-{side}"
        return (f'<g class="p-arm-{side}">'
                f'{self.edge(sx, sy, ex, ey, w1, dark)}<g class="{fc}">{self.edge(ex, ey, hx, hy, w2, dark)}</g>'
                f'{self.fill(sx, sy, ex, ey, w1, col, light)}<g class="{fc}">{self.fill(ex, ey, hx, hy, w2, col, light)}{hand}</g>'
                f'{sleeve}</g>')

    def sleeve_front(self, sx, sy, sg, grad, hem, scale=1.0, long=0):
        k = scale
        return (f'<path d="M{sx - sg * 30 * k:.0f} {sy - 22 * k:.0f} Q{sx + sg * 26 * k:.0f} {sy - 30 * k:.0f} {sx + sg * 42 * k:.0f} {sy + (30 + long) * k:.0f} '
                f'Q{sx + sg * 26 * k:.0f} {sy + (46 + long) * k:.0f} {sx + sg * 4 * k:.0f} {sy + (52 + long) * k:.0f} '
                f'Q{sx - sg * 22 * k:.0f} {sy + 30 * k:.0f} {sx - sg * 30 * k:.0f} {sy - 22 * k:.0f}z" fill="{self.G(grad)}"/>'
                f'<path d="M{sx + sg * 42 * k:.0f} {sy + (30 + long) * k:.0f} Q{sx + sg * 26 * k:.0f} {sy + (46 + long) * k:.0f} {sx + sg * 4 * k:.0f} {sy + (52 + long) * k:.0f}" '
                f'fill="none" stroke="{hem}" stroke-width="6" stroke-linecap="round"/>')

    def sleeve_side(self, cx, top, grad, hem, w=31, length=50):
        return (f'<path d="M{cx - w} {top} Q{cx} {top - 20} {cx + w} {top} L{cx + w - 2} {top + length} Q{cx} {top + length + 14} {cx - w + 2} {top + length}z" fill="{self.G(grad)}"/>'
                f'<path d="M{cx - w + 2} {top + length} Q{cx} {top + length + 14} {cx + w - 2} {top + length}" fill="none" stroke="{hem}" stroke-width="6" stroke-linecap="round"/>')

    def leg_side(self, side, far, hip, knee, ankle, sock, shoe_svg, top=None, w1=38, w2=34, dx=8, sock_h=24, cols=None):
        """bending side-view leg. shoe_svg(ax, ay, far) draws the shoe (inside the foot group). top = svg drawn on the thigh (shorts / trouser)
        cols = (near fill, near edge, near light, far fill, far edge) for trousers"""
        pal = self.pal
        hx, hy = hip
        kx, ky = knee
        ax, ay = ankle
        d = dx if far else 0
        if cols:
            sk, dk, lt = (cols[3], cols[4], None) if far else (cols[0], cols[1], cols[2])
        else:
            sk, dk, lt = (pal["SKINF"], pal["SKINF_D"], None) if far else (pal["SKIN"], pal["SKIN_D"], pal["SKIN_L"])
        sc = f"p-shin-{side}"
        sock_svg = (f'<rect x="{ax - w2 / 2 - 3 + d}" y="{ay - sock_h + 2}" width="{w2 + 6}" height="{sock_h}" rx="9" fill="{self.G(sock + ("f" if far else ""))}"/>') if sock else ""
        return (f'<g class="p-leg-{side}">'
                f'{self.edge(hx + d, hy, kx + d, ky, w1, dk)}<g class="{sc}">{self.edge(kx + d, ky, ax + d, ay, w2, dk)}</g>'
                f'{self.fill(hx + d, hy, kx + d, ky, w1, sk, lt, -6)}'
                f'<g class="{sc}">{self.fill(kx + d, ky, ax + d, ay, w2, sk, lt, -5)}{sock_svg}'
                f'<g class="p-foot-{side}">{shoe_svg(ax + d, ay, far)}</g></g>'
                f'{(top(hx + d, hy, far) if top else "")}</g>')
