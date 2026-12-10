"""Shared drawing kit for the realistic, hand-tuned diagrams (scripts/draw_realistic.py).

Everything here is original artwork for this project (MIT). The helpers build
shaded skin, limbs, hands, feet and a prone back seen from above, as SVG strings.
Gradients are collected in a Defs object and written once per diagram.
"""
import math as m

FONT = "&apos;Source Sans 3&apos;, Arial, Helvetica, sans-serif"
OUTL = "#9a6f53"
# skin tones: (edge shadow, core shadow, mid, highlight)
SKIN = ("#b68567", "#d4a986", "#e9c7a8", "#f8e4d2")
SKIN_FAR = ("#a87a5d", "#c49a79", "#d8b394", "#e9cdb4")
SKIN2 = ("#6e4630", "#8c5c3e", "#a87452", "#c99470")  # therapist, deeper tone

LBL_CSS = (".lbl .dot{fill:#fff;stroke:#333;stroke-width:2}.lbl text{fill:#222;font-weight:600}"
           ".lbl text.sub{font-weight:400;fill:#555}.ac{stroke:#d9772b}.acf{fill:#d9772b}")


def svg(w, h, body, title, defs="", css="", steps=0, cls="", bg="#fff"):
    root = ""
    if steps:
        root = f' class="an {cls} ' + " ".join(f"st{i}" for i in range(1, steps + 1)) + '"'
        css = "".join(f".an .s{i}{{opacity:0;transition:opacity .6s}}.an.st{i} .s{i}{{opacity:1}}" for i in range(2, steps + 1)) + css
    return (f'<svg xmlns="http://www.w3.org/2000/svg"{root} viewBox="0 0 {w} {h}" font-family="{FONT}" font-size="13">\n'
            f'<title>{title}</title>\n<style>{LBL_CSS}{css}</style>\n<defs>{defs}</defs>\n'
            f'<rect class="bg" width="{w}" height="{h}" fill="{bg}"/>\n{body}\n</svg>\n')


def lbl(text, tx, ty, px=None, py=None, anchor="start", size=13, sub=None, sdy=17, plate=False):
    dx = 10 if anchor == "start" else -10 if anchor == "end" else 0
    dy = 0 if anchor != "middle" else 20
    line = f'<path d="M{px},{py} L{tx},{ty}" stroke="#444" stroke-width="1.2" fill="none"/>' if px is not None else ""
    pl = ""
    if plate:
        wdt = max(len(text) * size * 0.56, len(sub or "") * 12 * 0.5) + 16
        x0 = tx + dx - 8 if anchor == "start" else tx + dx - wdt + 8 if anchor == "end" else tx - wdt / 2
        pl = f'<rect x="{x0:.0f}" y="{ty + dy - size - 2:.0f}" width="{wdt:.0f}" height="{(sdy + 26) if sub else (size + 12)}" rx="6" fill="#fff" opacity=".9" stroke="#d8d1c7"/>'
    return (f'<g class="lbl" data-label="{text}">{line}{pl}<circle class="dot" cx="{tx}" cy="{ty}" r="6"/>'
            f'<text x="{tx+dx}" y="{ty+dy+4}" text-anchor="{anchor}" font-size="{size}">{text}</text>'
            + (f'<text class="sub" x="{tx+dx}" y="{ty+dy+4+sdy}" text-anchor="{anchor}" font-size="12">{sub}</text>' if sub else "") + "</g>")


def smooth(pts, closed=True):
    n = len(pts); d = [f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"]
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        if not closed:
            p0 = pts[max(i - 1, 0)]; p3 = pts[min(i + 2, n - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    return " ".join(d) + (" Z" if closed else "")


def xf(pts, o=(0, 0), ang=0, s=1.0, flip=False):
    """Transform local points: optional mirror in x, scale, rotate (deg, clockwise), translate."""
    c, sn = m.cos(m.radians(ang)), m.sin(m.radians(ang))
    out = []
    for x, y in pts:
        if flip: x = -x
        x, y = x * s, y * s
        out.append((o[0] + x * c - y * sn, o[1] + x * sn + y * c))
    return out


class Defs:
    def __init__(self, prefix):
        self.p, self.items, self.n = prefix, [], 0

    def lin(self, stops, x1, y1, x2, y2, user=True):
        self.n += 1; gid = f"{self.p}g{self.n}"
        u = ' gradientUnits="userSpaceOnUse"' if user else ""
        st = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a is not None else "") + "/>" for o, c, a in stops)
        self.items.append(f'<linearGradient id="{gid}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"{u}>{st}</linearGradient>')
        return f"url(#{gid})"

    def rad(self, stops, cx, cy, r, fx=None, fy=None):
        self.n += 1; gid = f"{self.p}g{self.n}"
        f = f' fx="{fx:.1f}" fy="{fy:.1f}"' if fx is not None else ""
        st = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a is not None else "") + "/>" for o, c, a in stops)
        self.items.append(f'<radialGradient id="{gid}" cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}"{f} gradientUnits="userSpaceOnUse">{st}</radialGradient>')
        return f"url(#{gid})"

    def clip(self, d):
        self.n += 1; gid = f"{self.p}c{self.n}"
        self.items.append(f'<clipPath id="{gid}"><path d="{d}"/></clipPath>')
        return f"url(#{gid})"

    def raw(self, s):
        self.items.append(s)

    def __str__(self):
        return "".join(self.items)


def across(D, a, b, w, tone=SKIN, light=-1):
    """Cylinder shading across the segment a->b of width w. light=-1 lights the left/upper side."""
    dx, dy = b[0] - a[0], b[1] - a[1]; L = m.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    if light > 0: nx, ny = -nx, -ny
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    r = w / 2
    e, c, mid, hi = tone
    return D.lin([(0, e, None), (.12, c, None), (.32, hi, None), (.55, mid, None), (.85, c, None), (1, e, None)],
                 mx + nx * r, my + ny * r, mx - nx * r, my - ny * r)


def limb(D, pts, widths, tone=SKIN, light=-1, outline=OUTL, extra=""):
    """Organic tapered limb through pts (polyline) with a width per point.
    Base fill + per-segment cylinder shading clipped to the outline."""
    n = len(pts); L, R = [], []
    for i, (x, y) in enumerate(pts):
        if i == 0: dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == n - 1: dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
        else:
            dx1, dy1 = x - pts[i - 1][0], y - pts[i - 1][1]; l1 = m.hypot(dx1, dy1) or 1
            dx2, dy2 = pts[i + 1][0] - x, pts[i + 1][1] - y; l2 = m.hypot(dx2, dy2) or 1
            dx, dy = dx1 / l1 + dx2 / l2, dy1 / l1 + dy2 / l2
        l = m.hypot(dx, dy) or 1; nx, ny = -dy / l, dx / l
        r = widths[i] / 2
        L.append((x + nx * r, y + ny * r)); R.append((x - nx * r, y - ny * r))
    # rounded ends
    def cap(p, q, c):
        return [((p[0] + q[0]) / 2 + (c[0]) * 0.0, (p[1] + q[1]) / 2)]
    a0, a1 = pts[0], pts[1]
    d0 = m.hypot(a1[0] - a0[0], a1[1] - a0[1]) or 1
    t0 = ((a0[0] - a1[0]) / d0 * widths[0] * .35, (a0[1] - a1[1]) / d0 * widths[0] * .35)
    b0, b1 = pts[-1], pts[-2]
    d1 = m.hypot(b0[0] - b1[0], b0[1] - b1[1]) or 1
    t1 = ((b0[0] - b1[0]) / d1 * widths[-1] * .35, (b0[1] - b1[1]) / d1 * widths[-1] * .35)
    outline_pts = L + [(b0[0] + t1[0], b0[1] + t1[1])] + list(reversed(R)) + [(a0[0] + t0[0], a0[1] + t0[1])]
    d = smooth(outline_pts)
    cp = D.clip(d)
    sh = ""
    for i in range(n - 1):
        a, b = pts[i], pts[i + 1]
        w = max(widths[i], widths[i + 1]) * 1.15
        dx, dy = b[0] - a[0], b[1] - a[1]; l = m.hypot(dx, dy) or 1
        ux, uy = dx / l, dy / l; nx, ny = -uy, ux
        ext = w * 0.6
        A = (a[0] - ux * ext, a[1] - uy * ext); B = (b[0] + ux * ext, b[1] + uy * ext)
        if 0 < i: A = (a[0] - ux * 2, a[1] - uy * 2)
        if i < n - 2: B = (b[0] + ux * 2, b[1] + uy * 2)
        quad = [(A[0] + nx * w / 2, A[1] + ny * w / 2), (B[0] + nx * w / 2, B[1] + ny * w / 2), (B[0] - nx * w / 2, B[1] - ny * w / 2), (A[0] - nx * w / 2, A[1] - ny * w / 2)]
        g = across(D, a, b, w * 0.9, tone, light)
        sh += f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in quad)}" fill="{g}"/>'
    return (f'<g><path d="{d}" fill="{tone[2]}"/><g clip-path="{cp}">{sh}{extra}</g>'
            f'<path d="{d}" fill="none" stroke="{outline}" stroke-width="1.1"/></g>')


# ---------------------------------------------------------------- hands
# Local coordinates: wrist centre at (0,0), fingers point toward -y. Thumb on +x side
# (a right hand seen from the back, or a left hand seen palm up).
FINGERS = [  # base x, base y, length, width, splay (deg)
    (-13.5, -38, 24, 9.2, -6),  # little
    (-4.8, -42, 30, 10.2, -2),  # ring
    (4.2, -43.5, 33, 10.6, 0.5),  # middle
    (13, -41, 30, 10.2, 3.5),  # index
]


def _finger(base, L, w, ang, curl):
    # three phalanges, each bending 'curl' degrees toward the palm (foreshortened in top view)
    segs = [L * .44, L * .32, L * .24]
    pts = [base]; a = ang; p = base
    for k, s_ in enumerate(segs):
        s_ *= m.cos(m.radians(min(curl * (k + 1), 85)))
        p = (p[0] + s_ * m.sin(m.radians(a)), p[1] - s_ * m.cos(m.radians(a)))
        pts.append(p)
    return pts, [w, w * .95, w * .9, w * .8]


def hand(D, wrist, ang=0, s=1.0, flip=False, view="dorsal", curl=0, spread=1.0, tone=SKIN, thumb=None, nails=True):
    """A shaded hand. ang rotates clockwise from fingers-up. view 'dorsal' shows nails and knuckles,
    'palmar' shows creases. flip mirrors (thumb to -x). thumb: (angle offset, curl)."""
    T = lambda P: xf(P, wrist, ang, s, flip)
    out = []
    ta, tc = thumb or (0, 0)
    # thumb
    tb = (12, -6); tdir = 30 + ta
    tp, _ = _finger(tb, 42, 12.5, tdir, tc)
    out.append(limb(D, T(tp), [w * s for w in (18, 14.5, 12, 9.5)], tone))
    fing = []
    # palm
    palm = [(-14, -1), (-17.5, -18), (-19, -33), (-17, -42), (-8, -46), (4, -47.5), (14, -45), (19, -39), (22, -32), (25, -26), (22, -16), (15, -5), (7, 0), (0, 2)]
    pd_ = smooth(T(palm))
    c = T([(0, -24)])[0]
    g = D.rad([(0, tone[3], None), (.55, tone[2], None), (1, tone[1], None)], c[0] - 4 * s, c[1] - 4 * s, 30 * s)
    palm_svg = f'<path d="{pd_}" fill="{g}" stroke="{OUTL}" stroke-width="1.1"/>'
    # fingers
    tips = []
    for bx, by, L, w, sp in FINGERS:
        fp, fw = _finger((bx, by), L, w, sp * spread, curl)
        P = T(fp)
        fing.append(limb(D, P, [x * s for x in fw], tone))
        tips.append((P, fw))
    out.extend(fing); out.append(palm_svg)
    for bx, by, L, w, sp in FINGERS:
        fp, fw = _finger((bx, by), L, w, sp * spread, curl)
        if view == "dorsal":
            if nails and curl < 60:
                nb = fp[-2]; nt = fp[-1]
                vx, vy = nt[0] - nb[0], nt[1] - nb[1]; l = m.hypot(vx, vy) or 1
                ux, uy = vx / l, vy / l
                cx_, cy_ = nb[0] + vx * .62, nb[1] + vy * .62
                nl = [(cx_ - uy * w * .3 - ux * l * .32, cy_ + ux * w * .3 - uy * l * .32), (cx_ - uy * w * .32 + ux * l * .3, cy_ + ux * w * .32 + uy * l * .3),
                      (cx_ + uy * w * .32 + ux * l * .3, cy_ - ux * w * .32 + uy * l * .3), (cx_ + uy * w * .3 - ux * l * .32, cy_ - ux * w * .3 - uy * l * .32)]
                out.append(f'<path d="{smooth(T(nl))}" fill="#f3d3c6" stroke="#c99a86" stroke-width=".7" opacity=".95"/>')
            k = T([fp[1]])[0]
            out.append(f'<path d="M{k[0]-2.2*s:.1f},{k[1]:.1f} q{2.2*s:.1f},{1.6*s:.1f} {4.4*s:.1f},0" stroke="{OUTL}" stroke-width=".6" fill="none" opacity=".6"/>')
    if view == "dorsal":
        for bx, by, *_ in FINGERS:
            k = T([(bx, by + 3)])[0]
            out.append(f'<ellipse cx="{k[0]:.1f}" cy="{k[1]:.1f}" rx="{3*s:.1f}" ry="{2*s:.1f}" fill="{tone[3]}" opacity=".7"/>')
        tendon = [T([(bx * .6, -8), (bx, by + 4)]) for bx, by, *_ in FINGERS[1:]]
        for (p, q) in tendon:
            out.append(f'<path d="M{p[0]:.1f},{p[1]:.1f} L{q[0]:.1f},{q[1]:.1f}" stroke="{tone[1]}" stroke-width="{1.1*s:.1f}" opacity=".45" stroke-linecap="round"/>')
    else:
        cr = [smooth(T([(-17, -30), (-6, -33), (6, -36), (17, -40)]), False), smooth(T([(-17, -22), (-4, -26), (8, -28)]), False),
              smooth(T([(12, -36), (6, -24), (4, -10), (2, -2)]), False)]
        for d in cr:
            out.append(f'<path d="{d}" fill="none" stroke="{tone[0]}" stroke-width="{.9*s:.1f}" opacity=".55"/>')
    return "".join(out)


def forearm(D, elbow, wrist, s=1.0, tone=SKIN, sleeve=None):
    """Forearm from elbow to wrist (muscular near the elbow, slim at the wrist)."""
    ex, ey = elbow; wx, wy = wrist
    mid = (ex + (wx - ex) * .35, ey + (wy - ey) * .35)
    body = limb(D, [elbow, mid, wrist], [27 * s, 28 * s, 18 * s], tone)
    if sleeve:
        sl = (ex + (wx - ex) * .45, ey + (wy - ey) * .45)
        body += limb(D, [elbow, sl], [32 * s, 31 * s], sleeve, outline="#2a5e59")
    return body


# ---------------------------------------------------------------- prone back, seen from above
def prone_back(D, ox, oy, s=1.0, sheet=True):
    """Client lying face down, head to the left, seen from above. Returns (svg, landmarks).
    Coordinates: spine runs along y=0 from the neck (x=0) to the sacrum (x=300)."""
    T = lambda P: xf(P, (ox, oy), 0, s)
    out = []
    # arms resting beside the body
    for sg in (-1, 1):
        arm = T([(40, sg * 84), (90, sg * 100), (130, sg * 104), (185, sg * 104)])
        out.append(limb(D, arm, [40 * s, 32 * s, 28 * s, 20 * s], SKIN_FAR, light=-sg))
        h = T([(192, sg * 104)])[0]
        out.append(hand(D, h, ang=90, s=.78 * s, flip=(sg > 0), view="dorsal", curl=20, tone=SKIN_FAR))
    # torso outline
    half = [(-10, 16), (2, 30), (18, 58), (36, 80), (58, 84), (78, 76), (110, 70), (150, 62), (190, 56), (226, 60), (262, 68), (300, 72), (330, 72)]
    pts = half + [(x, -y) for x, y in reversed(half)]
    d = smooth(T(pts))
    g = D.lin([(0, SKIN[0], None), (.14, SKIN[1], None), (.32, SKIN[2], None), (.5, SKIN[3], None), (.68, SKIN[2], None), (.86, SKIN[1], None), (1, SKIN[0], None)],
              *T([(150, -80)])[0], *T([(150, 80)])[0])
    out.append(f'<path d="{d}" fill="{g}" stroke="{OUTL}" stroke-width="1.2"/>')
    cp = D.clip(d)
    inner = []
    # spine groove and erector bulges
    inner.append(f'<path d="{smooth(T([(10, 0), (100, 0), (200, 0), (300, 0)]), False)}" stroke="{SKIN[0]}" stroke-width="{3*s:.1f}" opacity=".55" fill="none"/>')
    for sg in (-1, 1):
        inner.append(f'<path d="{smooth(T([(60, sg * 11), (150, sg * 13), (230, sg * 15), (290, sg * 13)]), False)}" stroke="{SKIN[3]}" stroke-width="{9*s:.1f}" opacity=".55" fill="none" stroke-linecap="round"/>')
        inner.append(f'<path d="{smooth(T([(60, sg * 22), (150, sg * 25), (230, sg * 26)]), False)}" stroke="{SKIN[1]}" stroke-width="{2.5*s:.1f}" opacity=".35" fill="none"/>')
        # scapula
        sc = T([(38, sg * 24), (40, sg * 50), (60, sg * 62), (104, sg * 46), (110, sg * 34)])
        inner.append(f'<path d="{smooth(sc, False)}" stroke="{SKIN[0]}" stroke-width="{1.6*s:.1f}" opacity=".45" fill="none"/>')
        inner.append(f'<path d="{smooth(T([(44, sg * 34), (70, sg * 42), (96, sg * 38)]), False)}" stroke="{SKIN[3]}" stroke-width="{6*s:.1f}" opacity=".45" fill="none" stroke-linecap="round"/>')
        # trapezius edge and lat edge
        inner.append(f'<path d="{smooth(T([(2, sg * 30), (30, sg * 62), (120, sg * 20)]), False)}" stroke="{SKIN[1]}" stroke-width="{1.3*s:.1f}" opacity=".4" fill="none"/>')
        inner.append(f'<path d="{smooth(T([(110, sg * 66), (170, sg * 46), (230, sg * 36)]), False)}" stroke="{SKIN[1]}" stroke-width="{1.4*s:.1f}" opacity=".35" fill="none"/>')
    out.append(f'<g clip-path="{cp}">{"".join(inner)}</g>')
    # head in the face cradle (back of the head)
    hc = T([(-38, 0)])[0]
    out.append(limb(D, T([(-14, 0), (6, 0)]), [30 * s, 34 * s], SKIN))
    hg = D.rad([(0, "#7a5a44", None), (.7, "#5a3f2e", None), (1, "#3f2c20", None)], hc[0] + 4 * s, hc[1] - 6 * s, 34 * s)
    out.append(f'<ellipse cx="{hc[0]:.1f}" cy="{hc[1]:.1f}" rx="{30*s:.1f}" ry="{25*s:.1f}" fill="{hg}" stroke="#3a281c" stroke-width="1"/>')
    for k in range(-3, 4):
        out.append(f'<path d="M{hc[0]+18*s:.1f},{hc[1]+k*5*s:.1f} q{-16*s:.1f},{k*2*s:.1f} {-36*s:.1f},{k*3*s:.1f}" stroke="#2f2117" stroke-width=".8" opacity=".35" fill="none"/>')
    for sg in (-1, 1):
        e = T([(-36, sg * 25)])[0]
        out.append(f'<ellipse cx="{e[0]:.1f}" cy="{e[1]:.1f}" rx="{6*s:.1f}" ry="{3.5*s:.1f}" fill="{SKIN[1]}" stroke="{OUTL}" stroke-width=".8"/>')
    # drape over the hips
    if sheet:
        dr = T([(250, -96), (262, -60), (258, -20), (262, 20), (258, 60), (250, 96), (360, 104), (360, -104)])
        dg = D.lin([(0, "#ffffff", None), (.6, "#eef1f5", None), (1, "#cfd7e0", None)], *T([(250, 0)])[0], *T([(360, 0)])[0])
        out.append(f'<path d="{smooth(dr)}" fill="{dg}" stroke="#b9c1cb" stroke-width="1"/>')
        for yy in (-50, -10, 30, 70):
            out.append(f'<path d="{smooth(T([(270, yy), (300, yy + 6), (340, yy + 2)]), False)}" stroke="#c6cdd6" stroke-width="1.2" fill="none"/>')
    lm = {k: T([v])[0] for k, v in dict(neck=(0, 0), ltrap=(22, -40), rtrap=(22, 40), lscap=(70, -40), rscap=(70, 40), mid=(150, 0),
                                       lerect=(170, -16), rerect=(170, 16), low=(235, 0), lflank=(200, -40), rflank=(200, 40)).items()}
    return "".join(out), lm


def table_top(x, y, w, h, r=18):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="#efe7dc" stroke="#d3c5b2"/>'
            f'<rect x="{x+6}" y="{y+6}" width="{w-12}" height="{h-12}" rx="{r-4}" fill="#f8f5f0" stroke="#e2d9cc"/>')


# ---------------------------------------------------------------- feet, heads, torsos
SHIRT = ("#3d5568", "#4f6b80", "#6a879c", "#8aa5b8")


def foot_side(D, ankle, ang=0, s=1.0, tone=SKIN, flip=False):
    """Right foot seen from the medial side, toes to +x. ang: + = toes up (dorsiflexion)."""
    loc = [(-10, -8), (-16, 6), (-17, 18), (-10, 26), (4, 26), (24, 22), (48, 24), (64, 26), (74, 24), (76, 18), (68, 12), (48, 6), (24, -2), (10, -10)]
    P = xf(loc, ankle, -ang, s, flip)
    d = smooth(P)
    a = xf([(-17, 0)], ankle, -ang, s, flip)[0]; b = xf([(76, 0)], ankle, -ang, s, flip)[0]
    top = xf([(30, -6)], ankle, -ang, s, flip)[0]; bot = xf([(30, 28)], ankle, -ang, s, flip)[0]
    g = D.lin([(0, tone[3], None), (.45, tone[2], None), (.85, tone[1], None), (1, tone[0], None)], *top, *bot)
    arch = smooth(xf([(-6, 24), (14, 18), (34, 18), (50, 22)], ankle, -ang, s, flip), False)
    mall = xf([(0, -4)], ankle, -ang, s, flip)[0]
    toe = smooth(xf([(60, 24), (66, 16), (74, 20)], ankle, -ang, s, flip), False)
    return (f'<g><path d="{d}" fill="{g}" stroke="{OUTL}" stroke-width="1.1"/>'
            f'<path d="{arch}" fill="none" stroke="{tone[0]}" stroke-width="1.2" opacity=".5"/>'
            f'<ellipse cx="{mall[0]:.1f}" cy="{mall[1]:.1f}" rx="{5*s:.1f}" ry="{4*s:.1f}" fill="{tone[3]}" opacity=".8"/>'
            f'<path d="{toe}" fill="none" stroke="{OUTL}" stroke-width=".8" opacity=".6"/></g>')


def foot_back(D, ankle, tilt=0, s=1.0, tone=SKIN):
    """Right foot seen from behind. tilt + = sole turns in (inversion, toward -x), rotating about the ankle."""
    X = lambda P: xf(P, ankle, tilt, s)
    fore = [(-24, 26), (-20, 14), (0, 10), (22, 14), (30, 24), (26, 32), (0, 34), (-20, 33)]
    heel = [(-13, -8), (-15, 10), (-14, 24), (-8, 33), (0, 35), (8, 33), (14, 24), (15, 10), (13, -8)]
    gf = D.lin([(0, tone[1], None), (1, tone[0], None)], *X([(0, 10)])[0], *X([(0, 34)])[0])
    gh = D.rad([(0, tone[3], None), (.55, tone[2], None), (1, tone[1], None)], *X([(-3, 14)])[0], 26 * s)
    sole = smooth(X([(-22, 31), (0, 35), (26, 30)]), False)
    ach = X([(0, -10), (0, 20)])
    mm = X([(-14, -2)])[0]; lmall = X([(14, 4)])[0]
    return (f'<g><path d="{smooth(X(fore))}" fill="{gf}" stroke="{OUTL}" stroke-width="1"/>'
            f'<path d="{sole}" fill="none" stroke="#c48d76" stroke-width="2.4" opacity=".7"/>'
            f'<path d="{smooth(X(heel))}" fill="{gh}" stroke="{OUTL}" stroke-width="1.1"/>'
            f'<path d="M{ach[0][0]:.1f},{ach[0][1]:.1f} L{ach[1][0]:.1f},{ach[1][1]:.1f}" stroke="{tone[3]}" stroke-width="{5*s:.1f}" opacity=".6" stroke-linecap="round"/>'
            f'<ellipse cx="{mm[0]:.1f}" cy="{mm[1]:.1f}" rx="{4*s:.1f}" ry="{5*s:.1f}" fill="{tone[2]}" stroke="{OUTL}" stroke-width=".7"/>'
            f'<ellipse cx="{lmall[0]:.1f}" cy="{lmall[1]:.1f}" rx="{4*s:.1f}" ry="{5*s:.1f}" fill="{tone[2]}" stroke="{OUTL}" stroke-width=".7"/></g>')


def foot_front(D, ankle, rot=0, s=1.0, tone=SKIN):
    """Foot seen from the front, toes toward the viewer; rot turns the toes sideways (deg, + = to +x)."""
    k = m.sin(m.radians(rot))
    w = 19 * s
    toes = (ankle[0] + k * 34 * s, ankle[1] + 30 * s)
    loc = [(ankle[0] - w * .7, ankle[1] - 2 * s), (ankle[0] - w + k * 12 * s, ankle[1] + 18 * s), (toes[0] - w * .9, toes[1] + 4 * s), (toes[0], toes[1] + 9 * s),
           (toes[0] + w * .9, toes[1] + 4 * s), (ankle[0] + w + k * 12 * s, ankle[1] + 18 * s), (ankle[0] + w * .7, ankle[1] - 2 * s)]
    g = D.lin([(0, tone[3], None), (.6, tone[2], None), (1, tone[1], None)], ankle[0], ankle[1], toes[0], toes[1] + 9 * s)
    tl = "".join(f'<path d="M{toes[0]+(i-2)*6.5*s:.1f},{toes[1]+2*s:.1f} l{k*3*s:.1f},{7*s:.1f}" stroke="{OUTL}" stroke-width=".7" opacity=".55"/>' for i in range(1, 5))
    return f'<g><path d="{smooth(loc)}" fill="{g}" stroke="{OUTL}" stroke-width="1.1"/>{tl}</g>'


def head_front(D, c, s=1.0, tone=SKIN, hair="#5a3f2e", turn=0):
    x, y = c
    g = D.rad([(0, tone[3], None), (.6, tone[2], None), (1, tone[1], None)], x - 4 * s, y - 6 * s, 30 * s)
    out = [f'<ellipse cx="{x - 19*s:.1f}" cy="{y + 2*s:.1f}" rx="{4*s:.1f}" ry="{7*s:.1f}" fill="{tone[1]}" stroke="{OUTL}" stroke-width=".8"/>',
           f'<ellipse cx="{x + 19*s:.1f}" cy="{y + 2*s:.1f}" rx="{4*s:.1f}" ry="{7*s:.1f}" fill="{tone[1]}" stroke="{OUTL}" stroke-width=".8"/>',
           f'<path d="{smooth([(x - 18*s, y - 6*s), (x - 17*s, y + 12*s), (x - 8*s, y + 24*s), (x, y + 27*s), (x + 8*s, y + 24*s), (x + 17*s, y + 12*s), (x + 18*s, y - 6*s), (x + 12*s, y - 22*s), (x, y - 26*s), (x - 12*s, y - 22*s)])}" fill="{g}" stroke="{OUTL}" stroke-width="1.1"/>',
           f'<path d="{smooth([(x - 19*s, y - 2*s), (x - 18*s, y - 20*s), (x - 6*s, y - 30*s), (x + 8*s, y - 29*s), (x + 18*s, y - 20*s), (x + 19*s, y - 2*s), (x + 14*s, y - 14*s), (x + 2*s, y - 17*s), (x - 12*s, y - 13*s)])}" fill="{hair}"/>']
    ex = turn * 5 * s
    for sg in (-1, 1):
        out.append(f'<path d="M{x + sg*7*s - 3.5*s + ex:.1f},{y - 6*s:.1f} q{3.5*s:.1f},{-1.6*s:.1f} {7*s:.1f},0" stroke="{hair}" stroke-width="{1.4*s:.1f}" fill="none"/>')
        out.append(f'<ellipse cx="{x + sg*7*s + ex:.1f}" cy="{y + 1*s:.1f}" rx="{2.6*s:.1f}" ry="{1.6*s:.1f}" fill="#3b2a20"/>')
    out.append(f'<path d="M{x + ex:.1f},{y + 3*s:.1f} l{-2*s:.1f},{8*s:.1f} l{3*s:.1f},{1*s:.1f}" stroke="{tone[0]}" stroke-width="1" fill="none" opacity=".7"/>')
    out.append(f'<path d="M{x - 5*s + ex:.1f},{y + 16*s:.1f} q{5*s:.1f},{2.5*s:.1f} {10*s:.1f},0" stroke="#a5604e" stroke-width="{1.4*s:.1f}" fill="none"/>')
    return "".join(out)


def bust_front(D, cx, sy, s=1.0, bend=0, tone=SKIN, shirt=SHIRT, arms=True, hair="#5a3f2e"):
    """Front view from head to hips. sy = shoulder line. bend tilts the trunk sideways (deg, + = to +x)
    about the waist. Returns (svg, landmarks). Arms hang at the sides unless arms=False."""
    waist = (cx, sy + 118 * s)
    T = lambda P: xf([(p[0] - cx, p[1] - waist[1]) for p in P], waist, bend, 1.0)
    lm = {}
    out = []
    # hips and shorts (do not bend)
    hips = [(cx - 50 * s, sy + 110 * s), (cx - 56 * s, sy + 150 * s), (cx - 52 * s, sy + 180 * s), (cx + 52 * s, sy + 180 * s), (cx + 56 * s, sy + 150 * s), (cx + 50 * s, sy + 110 * s)]
    hg = D.lin([(0, "#55606b", None), (.5, "#7b8793", None), (1, "#4c5660", None)], cx - 56 * s, 0, cx + 56 * s, 0)
    out.append(f'<path d="{smooth(hips)}" fill="{hg}" stroke="#3f4850" stroke-width="1"/>')
    sl, sr = T([(cx - 62 * s, sy + 6 * s)])[0], T([(cx + 62 * s, sy + 6 * s)])[0]
    lm["lsh"], lm["rsh"] = sl, sr
    # neck and head
    nk = T([(cx, sy - 14 * s), (cx, sy - 30 * s)])
    out.append(limb(D, nk, [30 * s, 26 * s], tone))
    hc = T([(cx, sy - 58 * s)])[0]
    out.append(head_front(D, hc, s, tone, hair))
    lm["head"] = hc
    # shirt (fitted top)
    tor = [(cx - 64 * s, sy + 4 * s), (cx - 50 * s, sy - 8 * s), (cx - 16 * s, sy - 14 * s), (cx, sy - 4 * s), (cx + 16 * s, sy - 14 * s), (cx + 50 * s, sy - 8 * s), (cx + 64 * s, sy + 4 * s),
           (cx + 58 * s, sy + 40 * s), (cx + 48 * s, sy + 80 * s), (cx + 50 * s, sy + 118 * s), (cx - 50 * s, sy + 118 * s), (cx - 48 * s, sy + 80 * s), (cx - 58 * s, sy + 40 * s)]
    TP = T(tor)
    a, b = T([(cx - 60 * s, sy + 50 * s)])[0], T([(cx + 60 * s, sy + 50 * s)])[0]
    sg_ = D.lin([(0, shirt[0], None), (.25, shirt[2], None), (.45, shirt[3], None), (.7, shirt[2], None), (1, shirt[0], None)], *a, *b)
    out.append(f'<path d="{smooth(TP)}" fill="{sg_}" stroke="#2f4252" stroke-width="1.1"/>')
    fold = T([(cx - 30 * s, sy + 96 * s), (cx, sy + 102 * s), (cx + 30 * s, sy + 96 * s)])
    out.append(f'<path d="{smooth(fold, False)}" stroke="{shirt[0]}" stroke-width="1.2" fill="none" opacity=".6"/>')
    if arms:
        for sg, sh in ((-1, sl), (1, sr)):
            el = (sh[0] + sg * 8 * s, sh[1] + 84 * s); wr = (sh[0] + sg * 12 * s, sh[1] + 160 * s)
            out.append(limb(D, [sh, el], [34 * s, 24 * s], tone))
            out.append(forearm(D, el, wr, s * .95, tone))
            out.append(hand(D, wr, ang=180, s=.8 * s, view="palmar", flip=(sg > 0), curl=10, tone=tone))
    lm["waist"] = waist
    return "".join(out), lm
