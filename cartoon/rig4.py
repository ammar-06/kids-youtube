"""Geometry, arm IK and stretchy cartoon arms for the four-view characters (used by actor4 / moves4).

Hand positions and arm colours are read from each module's own SVG, so every character's hands land exactly
where they are aimed in every view. Stretchy ("rubber") arms take over when a target is out of reach of the real
arm (touch your head, cover your eyes, clap up high): they are polylines in the arm's own colours, drawn on top.
"""
import math
import re

# sleeve cap at the shoulder for the stretchy arm (fill, radius)
SLEEVE = {"mo4": ("url(#m4-shirt)", 26), "zara4": ("url(#z4-dots)", 26), "mom4": ("url(#mm4-teal)", 26),
          "dad4": ("url(#dd4-polo)", 30), "grandpa4": ("url(#gp4-ging)", 28), "biscuit4": (None, 0)}

# front-view landmarks in viewBox units: head = (cx, cy, rx, ry); ear = (dx from centre, y); knee / toe = y
LAND = {
    "mo4": dict(head=(200, 214, 128, 124), eyes=212, eye_dx=48, nose=(200, 250), mouth=(200, 292), chin=(200, 326), ear=(128, 232),
                cheek=(70, 270), tummy=(200, 470), knee=590, toe=622, hip=520),
    "zara4": dict(head=(200, 204, 124, 122), eyes=214, eye_dx=48, nose=(200, 252), mouth=(200, 290), chin=(200, 322), ear=(122, 230),
                  cheek=(74, 270), tummy=(200, 470), knee=585, toe=622, hip=520),
    "mom4": dict(head=(200, 150, 92, 104), eyes=158, eye_dx=36, nose=(200, 192), mouth=(200, 222), chin=(200, 250), ear=(88, 168),
                 cheek=(56, 200), tummy=(200, 480), knee=742, toe=880, hip=600),
    "dad4": dict(head=(200, 160, 94, 108), eyes=160, eye_dx=36, nose=(200, 196), mouth=(200, 232), chin=(200, 262), ear=(90, 172),
                 cheek=(58, 206), tummy=(200, 500), knee=734, toe=880, hip=596),
    "grandpa4": dict(head=(200, 262, 140, 132), eyes=222, eye_dx=50, nose=(200, 266), mouth=(200, 318), chin=(200, 380), ear=(140, 250),
                     cheek=(90, 260), tummy=(200, 580), knee=776, toe=880, hip=700),
    "biscuit4": dict(head=(200, 182, 120, 112), eyes=178, eye_dx=46, nose=(200, 226), mouth=(200, 262), chin=(200, 280), ear=(126, 200),
                     cheek=(72, 236), tummy=(200, 446), knee=560, toe=615, hip=510),
}

_GEOM = {}


def name(mod):
    return mod.__name__.split(".")[-1]


def geom(mod):
    """{view: {side: dict(S, E, H, L1, L2, edge, ew, fill, fw)}, 'cx': {view: x}}"""
    key = name(mod)
    if key in _GEOM:
        return _GEOM[key]
    s = mod.svg()
    dx = getattr(mod, "DX", 0)
    out = {}
    for chunk in re.split(r'<g class="vw vw-', s)[1:]:
        v = chunk.split('"')[0]
        out[v] = {}
        for side in "rl":
            i = chunk.find(f'class="p-fore-{side}"')
            paths = re.findall(r'<path d="M([\d.-]+) ([\d.-]+) L([\d.-]+) ([\d.-]+)" stroke="([^"]+)" stroke-width="([\d.]+)"', chunk[i:i + 4000])
            (ex, ey, hx, hy, ecol, ew) = paths[0]
            fill = next((p for p in paths[1:] if p[:4] == paths[0][:4]), paths[0])
            S = mod.PIV[v][f"arm-{side}"]
            E = (float(ex) + dx, float(ey) + dy0(mod))
            H = (float(hx) + dx, float(hy) + dy0(mod))
            out[v][side] = dict(S=S, E=E, H=H, L1=math.dist(S, E), L2=math.dist(E, H), edge=ecol, ew=float(ew), fill=fill[4], fw=float(fill[5]))
    out["cx"] = {v: (out[v]["r"]["S"][0] + out[v]["l"]["S"][0]) / 2 for v in out if v != "cx"}
    _GEOM[key] = out
    return out


def dy0(mod):
    return getattr(mod, "DY", 0)


def land(mod, view="front"):
    """landmarks for a view: the front values; the back view is the same picture seen from behind (mirror x)"""
    L = dict(LAND[name(mod)])
    if view == "3q":
        L = {k: ((v[0] + 18,) + tuple(v[1:]) if isinstance(v, tuple) and k not in ("ear", "cheek") else v) for k, v in L.items()}
    return L


def reach(g):
    return g["L1"] + g["L2"]


def nd(x):
    x = math.degrees(x)
    while x > 180:
        x -= 360
    while x < -180:
        x += 360
    return x


def ik(mod, view, side, tx, ty, out=1):
    """(arm, fore) rotations that put the hand at (tx, ty). out=1 elbow away from the body, -1 towards it."""
    g = geom(mod)[view][side]
    cx = geom(mod)["cx"][view]
    (sx, sy), (ex, ey), (hx, hy) = g["S"], g["E"], g["H"]
    L1, L2 = g["L1"], g["L2"]
    dx, dy = tx - sx, ty - sy
    d = max(abs(L1 - L2) + 1e-3, min(L1 + L2 - 1e-3, math.hypot(dx, dy)))
    base = math.atan2(dy, dx)
    alpha = math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
    best = None
    for sgn in (1, -1):
        a1 = base + sgn * alpha
        elx, ely = sx + L1 * math.cos(a1), sy + L1 * math.sin(a1)
        a2 = math.atan2(ty - ely, tx - elx)
        score = abs(elx - cx) * out
        if best is None or score > best[0]:
            best = (score, a1, a2)
    _, a1, a2 = best
    arm = nd(a1 - math.atan2(ey - sy, ex - sx))
    fore = nd((a2 - math.atan2(hy - ey, hx - ex)) - math.radians(arm))
    return arm, fore


def can_reach(mod, view, side, tx, ty, k=0.97):
    g = geom(mod)[view][side]
    return math.dist(g["S"], (tx, ty)) <= reach(g) * k


# ------------------------------------------------------------------ stretchy arms
def rubber_svg(mod):
    """drawn last inside .p-all; each side stays hidden until a stretchy move shows it"""
    g = geom(mod)["front"]
    sl, sr = SLEEVE.get(name(mod), (None, 0))
    out = ['<g class="rb">']
    for side in "rl":
        a = g[side]
        pts = f'{a["S"][0]},{a["S"][1]} {a["E"][0]},{a["E"][1]} {a["H"][0]},{a["H"][1]}'
        hr = a["fw"] * 0.78
        out.append(f'<g class="rb-{side}" opacity="0">'
                   f'<polyline class="rb-o" points="{pts}" fill="none" stroke="{a["edge"]}" stroke-width="{a["ew"]}" stroke-linecap="round" stroke-linejoin="round"/>'
                   f'<polyline class="rb-f" points="{pts}" fill="none" stroke="{a["fill"]}" stroke-width="{a["fw"]}" stroke-linecap="round" stroke-linejoin="round"/>'
                   f'<circle class="rb-h" cx="{a["H"][0]}" cy="{a["H"][1]}" r="{hr:.1f}" fill="{a["fill"]}" stroke="{a["edge"]}" stroke-width="2.5"/>'
                   + (f'<circle class="rb-s" cx="{a["S"][0]}" cy="{a["S"][1]}" r="{sr}" fill="{sl}"/>' if sl else "")
                   + '</g>')
    out.append('</g>')
    return "".join(out)


def rubber(a, side, keys, t_end, back=0.22):
    """keys = [(t, dur, ease, elbow(x, y), hand(x, y))]: the real arm hides, the stretchy one moves through the keys
    from the rest pose, then returns to rest by t_end and the real arm comes back."""
    g = geom(a.mod)[a.view][side]
    S, E, H = g["S"], g["E"], g["H"]

    def P(e, h):
        return f"{S[0]:.1f},{S[1]:.1f} {e[0]:.1f},{e[1]:.1f} {h[0]:.1f},{h[1]:.1f}"
    t0 = keys[0][0]
    sel = f".rb-{side}"
    a.tw(f".vw-{a.view} .p-arm-{side}", {"opacity": 0}, t0, "set")
    a.tw(sel, {"opacity": 1}, t0, "set")
    for k in ("o", "f"):
        a.tw(f"{sel} .rb-{k}", {"attr": {"points": P(E, H)}}, t0, "set")
    a.tw(f"{sel} .rb-h", {"attr": {"cx": H[0], "cy": H[1]}}, t0, "set")
    a.tw(f"{sel} .rb-s", {"attr": {"cx": S[0], "cy": S[1]}}, t0, "set")
    for (t, dur, ease, e, h) in keys:
        for k in ("o", "f"):
            a.tw(f"{sel} .rb-{k}", {"attr": {"points": P(e, h)}, "duration": dur, "ease": ease}, t)
        a.tw(f"{sel} .rb-h", {"attr": {"cx": round(h[0], 1), "cy": round(h[1], 1)}, "duration": dur, "ease": ease}, t)
    for k in ("o", "f"):
        a.tw(f"{sel} .rb-{k}", {"attr": {"points": P(E, H)}, "duration": back, "ease": "power2.in"}, t_end - back)
    a.tw(f"{sel} .rb-h", {"attr": {"cx": H[0], "cy": H[1]}, "duration": back, "ease": "power2.in"}, t_end - back)
    a.tw(f".vw-{a.view} .p-arm-{side}", {"opacity": 1}, t_end, "set")
    a.tw(sel, {"opacity": 0}, t_end, "set")


def elbow_for(mod, view, side, tx, ty, around_head=False):
    """a natural elbow point for a stretchy arm reaching (tx, ty)"""
    g = geom(mod)[view][side]
    (sx, sy) = g["S"]
    cx = geom(mod)["cx"][view]
    sg = -1 if sx < cx else 1
    if around_head:
        hx, hy, hrx, hry = land(mod, view)["head"]
        return (cx + sg * (hrx + g["fw"] * 0.9), min(sy - 12, hy + hry * 0.45))
    mx, my = (sx + tx) / 2, (sy + ty) / 2
    return (mx + sg * g["L1"] * 0.35, my + 6)
