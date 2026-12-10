#!/usr/bin/env python3
"""Regenerate the original SVG diagrams in data/diagrams/.

Every diagram here is an original drawing for this project (MIT). Labels are
<g class="lbl" data-label="..."> groups: the app hides their text for label
quizzes and question highlights, so keep data-label values in sync with any
"highlight" fields in data/areas/*.json (validate.py checks this).

Usage:
    python3 scripts/make_diagrams.py            # writes data/diagrams/*.svg
"""
import sys
from pathlib import Path
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "data" / "diagrams"
SKIN = "#ead7c5"
STYLE = (".ac{stroke:var(--c,#d9772b)}.ac .hd{fill:var(--c,#d9772b);stroke:none}.acf{fill:var(--c,#d9772b)}.acs{stroke:var(--c,#d9772b)}"
         ".pl1{fill:#2b59c3;fill-opacity:.16;stroke:#2b59c3;stroke-width:1.5}.pl2{fill:#0f7d73;fill-opacity:.12;stroke:#0f7d73;stroke-width:1.5}"
         ".pl3{fill:#d9772b;fill-opacity:.22;stroke:#d9772b;stroke-width:1.5}.lbl .dot{fill:#fff;stroke:#333;stroke-width:2}.lbl text{fill:#222;font-weight:600}")

def svg(w, h, body, title, dx=0, steps=0, css="", cls=""):
    """steps > 0 makes an animated, stepped diagram: elements with class sN appear at step N.
    The file lists every step class on the root so it shows the full picture on its own;
    the app removes them and steps through."""
    if dx: body = f'<g transform="translate({dx},0)">{body}</g>'
    root = ""
    if steps:
        root = f' class="an {cls} ' + " ".join(f"st{i}" for i in range(1, steps + 1)) + '"'
        css = "".join(f".an .s{i}{{opacity:0;transition:opacity .6s}}.an.st{i} .s{i}{{opacity:1}}" for i in range(2, steps + 1)) + css
    return (f'<svg xmlns="http://www.w3.org/2000/svg"{root} viewBox="0 0 {w} {h}" font-family="&apos;Source Sans 3&apos;, Arial, Helvetica, sans-serif" font-size="13">\n'
            f'<title>{title}</title>\n<style>{STYLE}{css}</style>\n<rect class="bg" width="{w}" height="{h}" fill="#fff"/>\n{body}\n</svg>\n')

def lbl(text, tx, ty, px=None, py=None, anchor="start", size=13, sub=None, sdx=0, sdy=22):
    """Label group: optional leader line from (px,py) to the dot at (tx,ty), text beside the dot."""
    dx = 10 if anchor == "start" else -10 if anchor == "end" else 0
    dy = 0 if anchor != "middle" else 20
    line = f'<line x1="{px}" y1="{py}" x2="{tx}" y2="{ty}" stroke="#555" stroke-width="1.2"/>' if px is not None else ""
    return (f'<g class="lbl" data-label="{text}">{line}<circle class="dot" cx="{tx}" cy="{ty}" r="6"/>'
            f'<text x="{tx+dx}" y="{ty+dy+4}" text-anchor="{anchor}" font-size="{size}">{text}</text>'
            + (f'<text class="sub" x="{tx+dx+sdx}" y="{ty+dy+4+sdy}" text-anchor="{anchor}" font-size="12" font-weight="400" fill="#555">{sub}</text>' if sub else '') + '</g>')

def _smooth(pts, closed=True):
    """Catmull-Rom spline through pts as a cubic Bezier path."""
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

# Right half of the body outline (viewer's right), anatomical position, base coords centred on x=200.
_HALF = [(200, 25), (213, 28), (221, 38), (223, 52), (221, 66), (215, 76), (207, 82), (209, 90), (212, 95),
         (228, 99), (243, 104), (253, 112), (257, 126), (257, 145), (255, 163), (254, 180), (258, 202), (263, 225),
         (267, 243), (274, 252), (277, 266), (272, 281), (263, 287), (256, 281), (254, 266), (252, 249), (246, 226),
         (240, 201), (238, 180), (238, 160), (237, 138), (236, 150), (234, 168), (232, 184), (237, 203), (243, 223),
         (243, 252), (239, 288), (233, 318), (234, 340), (234, 362), (229, 386), (226, 398), (233, 404), (231, 411),
         (214, 411), (206, 405), (207, 392), (208, 368), (211, 346), (208, 320), (206, 288), (204, 256), (200, 238)]
_BODY = _HALF + [(400 - x, y) for x, y in reversed(_HALF[1:-1])]

def figure(cx=200, top=30, s=1.0, back=False, gid="sk"):
    """Shaded human figure in anatomical position (front or back), draped at the pelvis."""
    def P(x, y): return (cx + (x - 200) * s, top + (y - 30) * s)
    def path(pts, closed=True): return _smooth([P(x, y) for x, y in pts], closed)
    g = f"{gid}{'b' if back else 'f'}{int(cx)}"
    out = [f'<defs><linearGradient id="{g}" x1="0" x2="1"><stop offset="0" stop-color="#cfa98b"/><stop offset=".22" stop-color="#ecd3bd"/>'
           f'<stop offset=".5" stop-color="#f4e0cd"/><stop offset=".78" stop-color="#ecd3bd"/><stop offset="1" stop-color="#c9a283"/></linearGradient>'
           f'<radialGradient id="{g}h" cx=".42" cy=".38" r=".7"><stop offset="0" stop-color="#f5e2d0"/><stop offset="1" stop-color="#d6b294"/></radialGradient></defs>']
    fx, fy = P(200, 412)
    out.append(f'<ellipse cx="{fx:.1f}" cy="{fy:.1f}" rx="{48*s:.1f}" ry="{6*s:.1f}" fill="#000" opacity=".08"/>')
    out.append(f'<path d="{path(_BODY)}" fill="url(#{g})" stroke="#a9826a" stroke-width="{1.2*s:.2f}"/>')
    hx, hy = P(200, 53)
    out.append(f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="{20*s:.1f}" ry="{26*s:.1f}" fill="url(#{g}h)" opacity=".9"/>')
    line = lambda pts, w=1.1, op=.55: f'<path d="{path(pts, False)}" fill="none" stroke="#a9826a" stroke-width="{w*s:.2f}" stroke-linecap="round" opacity="{op}"/>'
    mir = lambda pts: [(400 - x, y) for x, y in pts]
    if back:
        out.append(f'<path d="{path([(200, 24), (215, 28), (223, 44), (223, 62), (215, 76), (200, 80), (185, 76), (177, 62), (177, 44), (185, 28)])}" fill="#5b4334"/>')
        for side in (lambda p: p, mir):
            out.append(line(side([(208, 92), (226, 100), (243, 106)])))                     # trapezius edge
            out.append(line(side([(214, 112), (230, 116), (233, 136), (220, 150)]), op=.45))  # scapula
            out.append(line(side([(238, 186), (226, 194), (212, 198)]), op=.35))            # iliac crest
            out.append(line(side([(222, 322), (214, 326), (210, 322)]), op=.6))             # popliteal crease
            out.append(line(side([(245, 178), (252, 182)]), op=.5))                          # elbow
        out.append(line([(200, 96), (200, 196)], w=1.4, op=.45))                              # spine groove
        out.append(line([(200, 238), (214, 240), (230, 236)], op=.5) + line(mir([(214, 240), (230, 236)]), op=.5))
    else:
        out.append(f'<path d="{path([(200, 24), (216, 28), (225, 42), (224, 58), (220, 46), (208, 38), (192, 38), (180, 46), (176, 58), (175, 42), (184, 28)])}" fill="#5b4334"/>')
        for side in (lambda p: p, mir):
            ex, ey = P(*side([(208, 52)])[0]); out.append(f'<ellipse cx="{ex:.1f}" cy="{ey:.1f}" rx="{2.6*s:.1f}" ry="{1.6*s:.1f}" fill="#5a4636"/>')
            out.append(line(side([(204, 46), (213, 45)]), w=1.4, op=.7))                     # brow
            out.append(line(side([(210, 98), (226, 101), (242, 106)])))                     # clavicle
            out.append(line(side([(203, 128), (218, 136), (234, 130)]), op=.45))            # pectoral
            out.append(line(side([(236, 196), (222, 214), (204, 232)]), op=.5))            # inguinal line
            out.append(line(side([(214, 322), (222, 328), (230, 322)]), op=.45))            # patella
            out.append(line(side([(242, 178), (249, 184)]), op=.5))                          # elbow crease
        out.append(line([(200, 58), (198, 66), (202, 67)], op=.6) + line([(195, 72), (200, 73.5), (205, 72)], w=1.3, op=.7))
        out.append(line([(200, 112), (200, 172)], op=.3))                                     # linea alba
        nx, ny = P(200, 178); out.append(f'<ellipse cx="{nx:.1f}" cy="{ny:.1f}" rx="{1.8*s:.1f}" ry="{2.6*s:.1f}" fill="#b48c70"/>')
    # drape (briefs)
    drape = [(236, 196), (241, 214), (226, 226), (212, 236), (200, 240), (188, 236), (174, 226), (159, 214), (164, 196), (200, 199)]
    out.append(f'<path d="{path(drape)}" fill="#7f97ad" stroke="#617b92" stroke-width="{s:.2f}"/>')
    return "\n".join(out)

def arrow(x1, y1, x2, y2, cls="ac", w=3):
    import math
    a = math.atan2(y2 - y1, x2 - x1); L = 10
    hx1, hy1 = x2 - L * math.cos(a - .45), y2 - L * math.sin(a - .45)
    hx2, hy2 = x2 - L * math.cos(a + .45), y2 - L * math.sin(a + .45)
    return (f'<g class="{cls}"><line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path class="hd" d="M{x2:.1f},{y2:.1f} L{hx1:.1f},{hy1:.1f} L{hx2:.1f},{hy2:.1f} Z"/></g>')

def arc_arrow(cx, cy, r, a0, a1, cls="ac", w=3):
    import math
    pts = []
    n = 16
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    a = math.atan2(y2 - y1, x2 - x1); L = 10
    h = f'M{x2:.1f},{y2:.1f} L{x2-L*math.cos(a-.45):.1f},{y2-L*math.sin(a-.45):.1f} L{x2-L*math.cos(a+.45):.1f},{y2-L*math.sin(a+.45):.1f} Z'
    return f'<g class="{cls}"><path d="{d}" fill="none" stroke-width="{w}" stroke-linecap="round"/><path class="hd" d="{h}"/></g>'

def cap(x, y, text, size=12, anchor="middle", weight="400", fill="#555"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{fill}">{text}</text>'

D = {}

# 1. Directional terms
b = [figure(200, 40)]
b.append('<line x1="200" y1="30" x2="200" y2="450" stroke="#888" stroke-dasharray="6 5"/>')
b += [arrow(250, 120, 250, 60), arrow(250, 360, 250, 420), arrow(130, 330, 190, 330), arrow(210, 330, 275, 330),
      arrow(290, 178, 276, 118), arrow(292, 192, 304, 252)]
b += [lbl("Superior (cranial)", 250, 60, anchor="start"), lbl("Inferior (caudal)", 250, 422, anchor="start"),
      lbl("Midline", 200, 30, anchor="start"), lbl("Medial: toward the midline", 124, 330, anchor="end"),
      lbl("Lateral: away from the midline", 282, 330, anchor="start"),
      lbl("Proximal: nearer the trunk", 278, 110, anchor="start"), lbl("Distal: farther from the trunk", 306, 260, anchor="start")]
b.append(cap(20, 470, "Anatomical position: standing, facing forward, arms at the sides, palms forward.", anchor="start"))
b.append(cap(20, 490, "Anterior (ventral) = front. Posterior (dorsal) = back. Superficial = near the surface. Deep = farther in.", anchor="start"))
D["ap-directional"] = svg(660, 505, "\n".join(b), "Anatomical position and directional terms", dx=70)

# 2. Planes: OpenStax figure (CC BY 4.0, unlabelled version on Wikimedia Commons) with our labels
b = ['<image href="data/images/openstax/planes-of-body-unlabeled.jpg" x="40" y="20" width="538" height="632"/>']
b += [lbl("Sagittal plane: left and right", 620, 560, 406, 608, anchor="start", sub="Movements: flexion and extension", sdx=10),
      lbl("Frontal (coronal) plane: front and back", 620, 420, 452, 515, anchor="start", sub="Movements: abduction, adduction, lateral flexion", sdx=10),
      lbl("Transverse plane: upper and lower", 620, 250, 566, 270, anchor="start", sub="Movements: rotation (medial and lateral)", sdx=10)]
b.append(cap(40, 680, "Midsagittal (median) = equal halves. Parasagittal = unequal halves. Transverse sections are cross sections.", anchor="start"))
b.append(cap(40, 698, "Figure: OpenStax College, Anatomy &amp; Physiology (2013 edition), CC BY 4.0, via Wikimedia Commons; labels added.", 11, anchor="start"))
D["kin-planes"] = svg(930, 710, "\n".join(b), "Body planes and the movements in each")

# 3. Movement terms: 8 panels
panels = []
def panel(i, title, art, sub):
    x = (i % 4) * 185 + 10; y = (i // 4) * 190 + 10
    return (f'<g transform="translate({x},{y})"><rect x="-12" width="174" height="180" rx="10" fill="#f7f5f2" stroke="#e3ddd5"/>{art}'
            + lbl(title, 75, 136, anchor="middle", size=12, sub=sub, sdy=17) + '</g>')
bone = lambda x1, y1, x2, y2, w=10: f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{SKIN}" stroke-width="{w}" stroke-linecap="round"/>'
jt = lambda x, y: f'<circle cx="{x}" cy="{y}" r="6" fill="#c9b29d"/>'
# elbow flex/ext
panels.append(panel(0, "Flexion / extension", bone(50, 20, 50, 80) + bone(50, 80, 100, 40) + jt(50, 80) + arc_arrow(50, 80, 42, -10, -70), "angle closes / opens"))
# shoulder abduction
panels.append(panel(1, "Abduction / adduction", '<circle cx="75" cy="25" r="11" fill="#ead7c5"/>' + bone(75, 38, 75, 100, 22) + bone(64, 44, 30, 20) + bone(86, 44, 92, 105) + arc_arrow(64, 44, 48, 170, 215), "away from / toward the midline"))
# rotation
panels.append(panel(2, "Medial / lateral rotation", bone(75, 20, 75, 80) + bone(75, 80, 120, 80) + jt(75, 80) + '<ellipse cx="75" cy="50" rx="26" ry="8" fill="none" stroke="#999" stroke-dasharray="3 3"/>' + arc_arrow(75, 80, 40, 10, 60) + arc_arrow(75, 80, 40, -10, -60), "turns on its long axis"))
# circumduction
panels.append(panel(3, "Circumduction", bone(75, 20, 90, 95) + jt(75, 20) + '<ellipse cx="90" cy="100" rx="30" ry="10" fill="none" stroke-width="3" class="acs"/>' + arrow(118, 98, 112, 106), "limb draws a cone"))
# dorsi/plantar
panels.append(panel(4, "Dorsiflexion / plantar flexion", bone(55, 15, 55, 85, 14) + bone(55, 92, 110, 92, 12) + jt(55, 88) + arrow(115, 80, 115, 52) + arrow(125, 100, 125, 126), "toes up / toes down"))
# inversion/eversion
panels.append(panel(5, "Inversion / eversion", bone(75, 15, 75, 70, 14) + '<path d="M50,82 Q75,70 100,82 L96,98 Q75,104 54,98 Z" fill="#ead7c5"/>' + arc_arrow(75, 92, 34, 160, 210) + arc_arrow(75, 92, 34, 20, -30), "sole in / sole out"))
# pronation/supination
panels.append(panel(6, "Pronation / supination", bone(30, 60, 100, 60, 14) + '<ellipse cx="115" cy="60" rx="14" ry="10" fill="#ead7c5"/>' + arc_arrow(115, 60, 26, -60, 60), "palm down / palm up"))
# lateral flexion
panels.append(panel(7, "Lateral flexion", '<circle cx="90" cy="28" r="11" fill="#ead7c5"/>' + '<path d="M75,110 Q72,70 86,42" fill="none" stroke="#ead7c5" stroke-width="20" stroke-linecap="round"/>' + arc_arrow(75, 110, 70, -90, -60), "bends to the side"))
D["kin-movements"] = svg(760, 390, "\n".join(panels), "Movement terms at synovial joints", dx=12)

# 4. Endangerment sites (front + back)
b = [figure(260, 40), figure(540, 40, back=True), cap(260, 470, "Front", 13, weight="700"), cap(540, 470, "Back", 13, weight="700")]
sites_front = [
  ("Anterior triangle of the neck", 253, 101, 175, 60),
  ("Posterior triangle of the neck", 244, 108, 175, 95),
  ("Axilla", 224, 146, 175, 135),
  ("Antecubital fossa (inner elbow)", 214, 192, 175, 175),
  ("Xiphoid process", 260, 150, 175, 215),
  ("Femoral triangle", 232, 246, 175, 255),
]
sites_back = [
  ("Occipital nerves (below the skull)", 546, 92, 625, 60),
  ("Kidney area (below the 12th rib)", 556, 180, 625, 160),
  ("Cubital tunnel (ulnar nerve, elbow)", 578, 190, 625, 195),
  ("Popliteal fossa (back of the knee)", 560, 334, 625, 330),
]
for name, x, y, tx, ty in sites_front:
    b.append(f'<circle cx="{x}" cy="{y}" r="7" fill="#d23b3b" fill-opacity=".85"/>')
    b.append(lbl(name, tx, ty, x, y, anchor="end", size=14))
for name, x, y, tx, ty in sites_back:
    b.append(f'<circle cx="{x}" cy="{y}" r="7" fill="#d23b3b" fill-opacity=".85"/>')
    b.append(lbl(name, tx, ty, x, y, anchor="start", size=14))
b.append(cap(20, 495, "Not no-touch zones: use broad, flat, light pressure and avoid sustained or sharp pressure.", anchor="start"))
D["path-endangerment"] = svg(970, 510, "\n".join(b), "Endangerment sites, front and back", dx=70)

# 5. SOAP
rows = [("S", "Subjective: what the client reports", "Client states right shoulder pain is 6/10 when reaching."),
        ("O", "Objective: what you observe, palpate and do", "Elevated right shoulder; taut upper trapezius; 50 min Swedish."),
        ("A", "Assessment: changes and response to treatment", "Pain 3/10 after session; reaching range improved."),
        ("P", "Plan: next steps and self-care", "Rebook in 1 week; gentle neck stretches twice daily.")]
b = []
for i, (k, t, ex) in enumerate(rows):
    y = 15 + i * 95
    b.append(f'<rect x="15" y="{y}" width="570" height="82" rx="10" fill="#f7f5f2" stroke="#e3ddd5"/>')
    b.append(f'<rect x="15" y="{y}" width="70" height="82" rx="10" class="acf"/><text x="50" y="{y+52}" text-anchor="middle" font-size="36" font-weight="800" fill="#fff">{k}</text>')
    b.append(lbl(t, 105, y + 28, anchor="start", size=15))
    b.append(cap(115, y + 60, "Example: " + ex, 13, anchor="start"))
D["asmt-soap"] = svg(600, 400, "\n".join(b), "SOAP note sections")

# 6. Swedish strokes
b = []
def strip(i, name, desc, art):
    y = 12 + i * 86
    return (f'<rect x="12" y="{y}" width="576" height="76" rx="10" fill="#f7f5f2" stroke="#e3ddd5"/>'
            f'<g transform="translate(24,{y+10})"><rect width="210" height="56" rx="8" fill="#f2d9d0"/>'
            + "".join(f'<line x1="8" y1="{12+k*10}" x2="202" y2="{12+k*10}" stroke="#e2b8a8" stroke-width="2"/>' for k in range(4))
            + art + '</g>' + lbl(name, 250, y + 28, anchor="start", size=15, sub=desc, sdx=10, sdy=26))
b.append(strip(0, "Effleurage", "Gliding strokes; introduces touch, spreads lubricant, links areas.", arrow(20, 28, 190, 28, w=4)))
loops = "".join(arc_arrow(40 + k * 50, 28, 14, 200, 520) for k in range(4))
b.append(strip(1, "Petrissage", "Kneading: lift, squeeze and release the muscle belly.", loops))
b.append(strip(2, "Friction", "Moves tissue layers under the skin; cross-fiber goes across the fibers.", "".join(arrow(80 + k * 30, 46, 80 + k * 30, 12) for k in range(3)) + arrow(170, 12, 170, 46)))
b.append(strip(3, "Tapotement", "Percussion: light, rhythmic striking of the tissue.", "".join(f'<rect x="{20+k*36}" y="{8 if k%2 else 18}" width="10" height="26" rx="4" class="acf"/>' for k in range(5))))
b.append(strip(4, "Vibration", "Rhythmic trembling or shaking of the tissue.", '<polyline class="acs" fill="none" stroke-width="3" points="' + " ".join(f"{15+k*9},{28 + (10 if k%2 else -10)}" for k in range(21)) + '"/>'))
D["ben-strokes"] = svg(600, 445, "\n".join(b), "The five Swedish strokes")


# ---------------------------------------------------------------------------
# Posable shaded side-view figure (faces right). Angles in degrees from straight
# down; positive swings forward (toward +x). Returns (svg, landmarks).
import math as _m
NEAR, FAR, OUTL = "#ecd0b6", "#d4ae8e", "#a07a5f"
def _pt(p, L, a):
    return (p[0] + L * _m.sin(_m.radians(a)), p[1] + L * _m.cos(_m.radians(a)))
def _cap(a, b, wa, wb, fill, extra=0):
    """Tapered capsule from a to b (filled polygon plus end circles)."""
    dx, dy = b[0] - a[0], b[1] - a[1]; L = _m.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    ra, rb = wa / 2 + extra, wb / 2 + extra
    pts = [(a[0] + nx * ra, a[1] + ny * ra), (b[0] + nx * rb, b[1] + ny * rb), (b[0] - nx * rb, b[1] - ny * rb), (a[0] - nx * ra, a[1] - ny * ra)]
    return (f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}"/>'
            f'<circle cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="{ra:.1f}" fill="{fill}"/><circle cx="{b[0]:.1f}" cy="{b[1]:.1f}" r="{rb:.1f}" fill="{fill}"/>')
def _limb(segs, fill, shade=True):
    """segs: list of (a, b, wa, wb). Outline pass, fill pass, then a soft front highlight."""
    o = "".join(_cap(a, b, wa, wb, OUTL, 1.2) for a, b, wa, wb in segs)
    f = "".join(_cap(a, b, wa, wb, fill) for a, b, wa, wb in segs)
    h = ""
    if shade:
        for a, b, wa, wb in segs:
            dx, dy = b[0] - a[0], b[1] - a[1]; L = _m.hypot(dx, dy) or 1
            nx, ny = dy / L, -dx / L  # toward the figure's front/top
            if nx < 0: nx, ny = -nx, -ny
            off = 0.22
            h += f'<line x1="{a[0]+nx*wa*off:.1f}" y1="{a[1]+ny*wa*off:.1f}" x2="{b[0]+nx*wb*off:.1f}" y2="{b[1]+ny*wb*off:.1f}" stroke="#fbeee2" stroke-width="{min(wa,wb)*0.28:.1f}" stroke-linecap="round" opacity=".55"/>'
            h += f'<line x1="{a[0]-nx*wa*0.3:.1f}" y1="{a[1]-ny*wa*0.3:.1f}" x2="{b[0]-nx*wb*0.3:.1f}" y2="{b[1]-ny*wb*0.3:.1f}" stroke="#9c7457" stroke-width="{min(wa,wb)*0.18:.1f}" stroke-linecap="round" opacity=".22"/>'
    return f"<g>{o}{f}{h}</g>"
def _foot(ankle, ang, fill):
    """Foot from the ankle; ang 0 = sole flat, positive = toes up."""
    c, s_ = _m.cos(_m.radians(-ang)), _m.sin(_m.radians(-ang))
    loc = [(-9, 2), (-7, 10), (8, 12), (34, 12), (38, 8), (30, 3), (8, -4)]
    pts = [(ankle[0] + x * c - y * s_, ankle[1] + x * s_ + y * c) for x, y in loc]
    d = _smooth(pts)
    return f'<path d="{d}" fill="{fill}" stroke="{OUTL}" stroke-width="1.2"/>'
def side_figure(pose, hip=(0, 0), s=1.0):
    P = dict(lean=0, nthigh=0, nshin=0, nfoot=0, fthigh=0, fshin=0, ffoot=0, narm=0, nfore=0, farm=0, ffore=0, head=0)
    P.update(pose)
    T, UA, FA, TH, SH = 116 * s, 62 * s, 56 * s, 96 * s, 90 * s
    H = hip
    lm = {"hip": H}
    up = lambda p, L, a: (p[0] + L * _m.sin(_m.radians(a)), p[1] - L * _m.cos(_m.radians(a)))
    sh = up(H, T * 0.94, P["lean"]); lm["shoulder"] = sh
    neck = up(H, T * 1.04, P["lean"])
    def legs(th, sn, ft):
        k = _pt(H, TH, th); a = _pt(k, SH, sn); return k, a, ft
    def torso_local(f, u):
        a = _m.radians(P["lean"]); ux, uy = _m.sin(a), -_m.cos(a); fx, fy = _m.cos(a), _m.sin(a)
        f = f * 1.25
        return (H[0] + f * s * fx + u * (T / 120) * ux, H[1] + f * s * fy + u * (T / 120) * uy)
    out = []
    # far arm
    e = _pt(sh, UA, P["farm"]); w = _pt(e, FA, P["ffore"])
    out.append(_limb([(sh, e, 15 * s, 12 * s), (e, w, 12 * s, 9 * s)], FAR, False) + f'<ellipse cx="{_pt(w, 9*s, P["ffore"])[0]:.1f}" cy="{_pt(w, 9*s, P["ffore"])[1]:.1f}" rx="{6*s:.1f}" ry="{9*s:.1f}" fill="{FAR}" stroke="{OUTL}"/>')
    # far leg
    k, a, ft = legs(P["fthigh"], P["fshin"], P["ffoot"])
    out.append(_foot(a, ft, FAR) + _limb([(H, k, 30 * s, 20 * s), (k, a, 19 * s, 11 * s)], FAR, False))
    lm["ffoot"] = (a, ft)
    # torso
    TP = [(14, -12), (16, 10), (13, 40), (15, 70), (20, 92), (15, 110), (8, 124), (-6, 126), (-14, 112), (-19, 90), (-13, 55), (-20, 22), (-25, 2), (-15, -16), (0, -20)]
    tp = [torso_local(f, u) for f, u in TP]
    out.append(f'<path d="{_smooth(tp)}" fill="url(#sf-torso)" stroke="{OUTL}" stroke-width="1.2"/>')
    # near leg
    k, a, ft = legs(P["nthigh"], P["nshin"], P["nfoot"])
    lm["knee"], lm["ankle"] = k, a
    out.append(_foot(a, ft, NEAR) + _limb([(H, k, 32 * s, 21 * s), (k, a, 20 * s, 11 * s)], NEAR))
    out.append(f'<circle cx="{k[0]+5*s:.1f}" cy="{k[1]:.1f}" r="{5*s:.1f}" fill="none" stroke="{OUTL}" stroke-width=".9" opacity=".5"/>')
    lm["nfoot"] = (a, ft)
    # drape
    DP = [(15, -10), (16, 16), (-21, 18), (-25, 0), (-15, -15), (0, -19)]
    dpts = [torso_local(f, u) for f, u in DP] + [_pt(H, 26 * s, P["nthigh"])]
    out.append(f'<path d="{_smooth(dpts)}" fill="#7f97ad" stroke="#617b92" stroke-width="1"/>')
    # near arm
    e = _pt(sh, UA, P["narm"]); w = _pt(e, FA, P["nfore"]); hd = _pt(w, 9 * s, P["nfore"])
    lm["wrist"] = w; lm["elbow"] = e
    out.append(_limb([(sh, e, 16 * s, 13 * s), (e, w, 13 * s, 9 * s)], NEAR) + f'<ellipse cx="{hd[0]:.1f}" cy="{hd[1]:.1f}" rx="{6*s:.1f}" ry="{9.5*s:.1f}" fill="{NEAR}" stroke="{OUTL}" transform="rotate({-P["nfore"]:.1f} {hd[0]:.1f} {hd[1]:.1f})"/>')
    # neck and head
    hc = up(neck, 22 * s, P["lean"] + P["head"]); hc = (hc[0] + 3 * s, hc[1])
    out.append(_limb([(neck, up(neck, 10 * s, P["lean"]), 15 * s, 14 * s)], NEAR, False))
    out.append(f'<ellipse cx="{hc[0]:.1f}" cy="{hc[1]:.1f}" rx="{19*s:.1f}" ry="{22*s:.1f}" fill="url(#sf-head)" stroke="{OUTL}" stroke-width="1.2"/>')
    out.append(f'<path d="M{hc[0]+17*s:.1f},{hc[1]-2*s:.1f} l{5*s:.1f},{7*s:.1f} l{-5*s:.1f},{2*s:.1f}" fill="{NEAR}" stroke="{OUTL}" stroke-width="1"/>')
    out.append(f'<path d="M{hc[0]-19*s:.1f},{hc[1]+2*s:.1f} C{hc[0]-22*s:.1f},{hc[1]-22*s:.1f} {hc[0]+6*s:.1f},{hc[1]-32*s:.1f} {hc[0]+17*s:.1f},{hc[1]-12*s:.1f} C{hc[0]+4*s:.1f},{hc[1]-16*s:.1f} {hc[0]-6*s:.1f},{hc[1]-8*s:.1f} {hc[0]-8*s:.1f},{hc[1]+10*s:.1f} Z" fill="#5b4334"/>')
    ear = (hc[0] - 3 * s, hc[1] + 2 * s)
    out.append(f'<ellipse cx="{ear[0]:.1f}" cy="{ear[1]:.1f}" rx="{4*s:.1f}" ry="{6.5*s:.1f}" fill="#e3bea0" stroke="{OUTL}" stroke-width=".9"/>')
    out.append(f'<circle cx="{hc[0]+11*s:.1f}" cy="{hc[1]-3*s:.1f}" r="{1.6*s:.1f}" fill="#4a3829"/>')
    lm["ear"] = (ear[0], ear[1] + 6 * s)
    return "\n".join(out), lm
SF_DEFS = ('<defs><linearGradient id="sf-torso" x1="0" x2="1"><stop offset="0" stop-color="#d6b193"/><stop offset=".55" stop-color="#efd6bf"/><stop offset="1" stop-color="#dcb99c"/></linearGradient>'
           '<radialGradient id="sf-head" cx=".6" cy=".4" r=".7"><stop offset="0" stop-color="#f4e0cd"/><stop offset="1" stop-color="#d9b597"/></radialGradient></defs>')
def placed(pose, x, floor, s=1.0):
    """Side figure with its lowest foot point on the floor line."""
    svg_, lm = side_figure(pose, (0, 0), s)
    lows = []
    for key in ("nfoot", "ffoot"):
        (ax, ay), ang = lm[key]
        c, s_ = _m.cos(_m.radians(-ang)), _m.sin(_m.radians(-ang))
        lows += [ay + px * s_ + py * c for px, py in [(-9, 2), (-7, 10), (8, 12), (34, 12)]]
    dy = floor - max(lows)
    move = lambda p: (p[0] + x, p[1] + dy)
    lm2 = {k: (move(v[0]), v[1]) if k in ("nfoot", "ffoot") else move(v) for k, v in lm.items()}
    return f'<g transform="translate({x:.1f},{dy:.1f})">{svg_}</g>', lm2

# 7. Body mechanics (shaded posable figures)
def front_stance(cx, floor, s=1.0):
    """Front view, horse stance: feet wide, knees soft, hands on the table."""
    hip_y = floor - 178 * s
    out = []
    H = (cx, hip_y)
    for sg in (-1, 1):
        hj = (cx + sg * 16 * s, hip_y)
        k = (cx + sg * 48 * s, hip_y + 88 * s); an = (cx + sg * 58 * s, floor - 14 * s)
        out.append(_limb([(hj, k, 30 * s, 21 * s), (k, an, 20 * s, 11 * s)], NEAR))
        out.append(f'<ellipse cx="{an[0] + sg * 6 * s:.1f}" cy="{floor - 6 * s:.1f}" rx="{15*s:.1f}" ry="{7*s:.1f}" fill="{NEAR}" stroke="{OUTL}"/>')
    tor = [(-34, -112), (-30, -80), (-24, -40), (-28, -6), (-24, 14), (0, 18), (24, 14), (28, -6), (24, -40), (30, -80), (34, -112), (14, -120), (-14, -120)]
    out.append(f'<path d="{_smooth([(cx + x * s, hip_y + y * s) for x, y in tor])}" fill="url(#sf-torso)" stroke="{OUTL}" stroke-width="1.2"/>')
    out.append(f'<path d="{_smooth([(cx + x * s, hip_y + y * s) for x, y in [(-27, -8), (27, -8), (25, 12), (10, 22), (0, 26), (-10, 22), (-25, 12)]])}" fill="#7f97ad" stroke="#617b92"/>')
    for sg in (-1, 1):
        sh = (cx + sg * 30 * s, hip_y - 108 * s); e = (cx + sg * 40 * s, hip_y - 56 * s); w = (cx + sg * 30 * s, hip_y - 10 * s)
        out.append(_limb([(sh, e, 15 * s, 12 * s), (e, w, 12 * s, 9 * s)], NEAR))
        out.append(f'<ellipse cx="{w[0]:.1f}" cy="{w[1] + 8 * s:.1f}" rx="{6*s:.1f}" ry="{9*s:.1f}" fill="{NEAR}" stroke="{OUTL}"/>')
    hc = (cx, hip_y - 150 * s)
    out.append(_limb([((cx, hip_y - 118 * s), (cx, hip_y - 130 * s), 15 * s, 14 * s)], NEAR, False))
    out.append(f'<ellipse cx="{hc[0]:.1f}" cy="{hc[1]:.1f}" rx="{18*s:.1f}" ry="{22*s:.1f}" fill="url(#sf-head)" stroke="{OUTL}" stroke-width="1.2"/>')
    out.append(f'<path d="{_smooth([(hc[0] + x * s, hc[1] + y * s) for x, y in [(-19, 2), (-17, -16), (0, -24), (17, -16), (19, 2), (12, -10), (-12, -10)]])}" fill="#5b4334"/>')
    for sg in (-1, 1):
        out.append(f'<ellipse cx="{hc[0] + sg * 7 * s:.1f}" cy="{hc[1] + 1 * s:.1f}" rx="{2.4*s:.1f}" ry="{1.5*s:.1f}" fill="#4a3829"/>')
    out.append(f'<path d="M{hc[0] - 5*s:.1f},{hc[1] + 12*s:.1f} q{5*s:.1f},{3*s:.1f} {10*s:.1f},0" fill="none" stroke="{OUTL}" stroke-width="1.2"/>')
    return "\n".join(out), {"knee": (cx + 48 * s, hip_y + 88 * s), "foot": (cx + 58 * s, floor - 6 * s), "wrist": (cx + 30 * s, hip_y - 10 * s)}

b = [SF_DEFS]
FLOOR = 330
bow, blm = placed(dict(lean=26, nthigh=38, nshin=6, nfoot=0, fthigh=-30, fshin=-30, ffoot=0, narm=78, nfore=100, farm=70, ffore=96, head=-10), 140, FLOOR, 0.82)
wx, wy = blm["wrist"]
ty = wy + 10
b.append(f'<rect x="{wx - 20:.0f}" y="{ty:.0f}" width="240" height="14" rx="4" fill="#b89a7b" stroke="#8f7458"/>'
         f'<rect x="{wx - 6:.0f}" y="{ty + 14:.0f}" width="8" height="{FLOOR - ty - 14:.0f}" fill="#9c8166"/><rect x="{wx + 196:.0f}" y="{ty + 14:.0f}" width="8" height="{FLOOR - ty - 14:.0f}" fill="#9c8166"/>')
b.append(f'<path d="M{wx - 18:.0f},{ty:.0f} C{wx + 20:.0f},{ty - 30:.0f} {wx + 170:.0f},{ty - 34:.0f} {wx + 218:.0f},{ty:.0f} Z" fill="#eef1f4" stroke="#c5ccd4"/>')
b.append(bow)
b.append(arrow(wx + 24, ty - 34, wx + 110, ty - 34))
b.append(f'<line x1="0" y1="{FLOOR}" x2="460" y2="{FLOOR}" stroke="#cfc6bb" stroke-width="2"/>')
(fax, fay), _ = blm["ffoot"]
b += [lbl("Bow (lunge) stance: long strokes along the table", 20, 30, anchor="start", size=14),
      lbl("Back foot stays on the floor; push from the legs", 20, FLOOR + 30, fax - 4, fay + 8, anchor="start"),
      lbl("Back straight; lean in from the core", 300, 190, blm["shoulder"][0] + 6, blm["shoulder"][1] + 40, anchor="start"),
      lbl("Wrists neutral, joints stacked", wx + 40, ty - 60, wx, wy, anchor="start")]
ox = 640
horse, hlm = front_stance(ox, FLOOR, 0.82)
b.append(f'<rect x="{ox - 95}" y="{FLOOR - 162}" width="190" height="14" rx="4" fill="#b89a7b" fill-opacity=".95" stroke="#8f7458"/>'
         f'<rect x="{ox - 82}" y="{FLOOR - 148}" width="8" height="148" fill="#9c8166"/><rect x="{ox + 74}" y="{FLOOR - 148}" width="8" height="148" fill="#9c8166"/>')
b.append(horse)
b.append(f'<line x1="520" y1="{FLOOR}" x2="780" y2="{FLOOR}" stroke="#cfc6bb" stroke-width="2"/>')
b += [lbl("Horse stance: work directly in front", 520, 30, anchor="start", size=14),
      lbl("Feet wide, knees soft", ox + 70, FLOOR - 40, hlm["knee"][0] + 6, hlm["knee"][1], anchor="start")]
b.append(cap(20, FLOOR + 62, "Table height: AMTA suggests starting at about half your own height, then adjusting for leg and torso length.", anchor="start", size=13))
D["prac-body-mechanics"] = svg(860, 410, "\n".join(b), "Body mechanics: bow and horse stances")

# ---- Batch 2: Assessment ----
def box(x, y, w, h, title, sub, fill="#f7f5f2"):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="#e3ddd5"/>'
            + lbl(title, x + w / 2, y + 22, anchor="middle", size=14, sub=sub, sdy=20).replace(f'y="{y+22+20+4}"', f'y="{y+44}"'))

# Session flow
steps = [("1. Intake and health history", "interview, form, medications, goals"),
         ("2. Informed consent", "explain plan, benefits, risks, right to stop"),
         ("3. Assessment", "visual, palpation, range of motion"),
         ("4. Treatment", "within scope; check in on pressure"),
         ("5. Reassessment", "how did the tissue and client respond?"),
         ("6. Document and plan", "SOAP note, self-care, next visit")]
b = []
pos = [(20, 20), (300, 20), (580, 20), (580, 190), (300, 190), (20, 190)]
for (t, sub), (x, y) in zip(steps, pos):
    b.append(f'<rect x="{x}" y="{y}" width="250" height="110" rx="12" fill="#f7f5f2" stroke="#e3ddd5"/>')
    b.append(lbl(t, x + 16, y + 34, anchor="start", size=15, sub=sub, sdx=0, sdy=26))
b += [arrow(272, 75, 296, 75), arrow(552, 75, 576, 75), arrow(705, 132, 705, 186), arrow(576, 245, 554, 245), arrow(296, 245, 274, 245)]
b.append(arrow(145, 186, 145, 134))
b.append(cap(20, 330, "Next visit starts again at intake: ask what changed since last time and update the health history.", anchor="start"))
D["asmt-session-flow"] = svg(850, 345, "\n".join(b), "How a massage session is organized")

# Plumb line, lateral view (figure faces right)
b = [SF_DEFS]
fig_, lm = placed(dict(nthigh=-2, nshin=1, fthigh=1, fshin=0, narm=-3, nfore=4, farm=3, ffore=8), 200, 470, 1.18)
b.append(f'<line x1="120" y1="470" x2="300" y2="470" stroke="#cfc6bb" stroke-width="2"/>')
b.append(fig_)
LX = lm["hip"][0]
b.append(f'<line x1="{LX:.1f}" y1="14" x2="{LX:.1f}" y2="470" stroke="#2b59c3" stroke-width="2" stroke-dasharray="7 5"/>')
b.append(f'<path d="M{LX-6:.1f},470 L{LX+6:.1f},470 L{LX:.1f},482 Z" fill="#2b59c3"/>')
marks = [("Earlobe", lm["ear"][1]), ("Shoulder joint", lm["shoulder"][1]), ("Greater trochanter", lm["hip"][1]),
         ("Slightly in front of the knee joint", lm["knee"][1]), ("Slightly in front of the lateral malleolus", lm["ankle"][1])]
for name, y in marks:
    b.append(f'<circle cx="{LX:.1f}" cy="{y:.1f}" r="4" fill="#2b59c3"/>')
    b.append(lbl(name, 330, round(y), LX + 2, y, anchor="start"))
b.append(cap(20, 505, "Side view of ideal standing posture: the plumb line falls through these landmarks.", anchor="start"))
D["asmt-plumb"] = svg(640, 520, "\n".join(b), "Plumb line landmarks, side view")

# Spinal curves
def spine(cx, pts, back=False, gid="vb"):
    """Shaded vertebral column along a smooth path: 7 cervical, 12 thoracic, 5 lumbar, then the sacrum.
    Side view faces right, so spinous processes point left (posterior). back=True draws a posterior view."""
    import math
    def cr(p0, p1, p2, p3, t):
        return tuple(0.5 * ((2 * p1[i]) + (-p0[i] + p2[i]) * t + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * t * t + (-p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]) * t ** 3) for i in range(2))
    P = [pts[0]] + pts + [pts[-1]]
    samples = []
    for i in range(1, len(P) - 2):
        for k in range(16):
            samples.append(cr(P[i - 1], P[i], P[i + 1], P[i + 2], k / 16))
    samples.append(pts[-1])
    acc = [0.0]
    for a_, b_ in zip(samples, samples[1:]):
        acc.append(acc[-1] + math.hypot(b_[0] - a_[0], b_[1] - a_[1]))
    sizes = [8] * 7 + [11] * 12 + [15] * 5
    weights = [s_ + 3 for s_ in sizes]
    total = sum(weights) + 10
    out = [f'<defs><linearGradient id="{gid}" x1="0" x2="1"><stop offset="0" stop-color="#d9c6a5"/><stop offset=".45" stop-color="#f6ecd9"/><stop offset="1" stop-color="#cdb893"/></linearGradient></defs>']
    pos = 0
    def at(frac):
        t = acc[-1] * frac
        k = min(range(len(acc)), key=lambda i: abs(acc[i] - t))
        k2 = min(k + 1, len(samples) - 1); k1 = max(k - 1, 0)
        ang = math.degrees(math.atan2(samples[k2][1] - samples[k1][1], samples[k2][0] - samples[k1][0])) - 90
        return samples[k], ang
    for j, sz in enumerate(sizes):
        pos += weights[j] / 2
        (x, y), ang = at(pos / total)
        pos += weights[j] / 2
        h = sz * 0.75 + 3; wv = sz * 1.5 + 6
        g = [f'<g transform="translate({cx + x:.1f},{y:.1f}) rotate({ang:.1f})">']
        if back:
            g.append(f'<rect x="{-wv*0.95:.1f}" y="{-1.6:.1f}" width="{wv*1.9:.1f}" height="3.2" rx="1.6" fill="#d8c5a3" stroke="#a88f6c" stroke-width=".8"/>')
            g.append(f'<rect x="{-wv/2:.1f}" y="{-h/2:.1f}" width="{wv:.1f}" height="{h:.1f}" rx="3" fill="url(#{gid})" stroke="#9e8461" stroke-width="1"/>')
            g.append(f'<ellipse cx="0" cy="0" rx="{sz*0.22+1:.1f}" ry="{h*0.32:.1f}" fill="#cbb58f" stroke="#9e8461" stroke-width=".8"/>')
        else:
            g.append(f'<path d="M{-wv*0.35:.1f},{-h*0.3:.1f} L{-wv*0.35 - sz*1.1:.1f},{h*0.45:.1f} L{-wv*0.35 - sz*0.8:.1f},{h*0.75:.1f} L{-wv*0.2:.1f},{h*0.25:.1f} Z" fill="#e4d4b8" stroke="#9e8461" stroke-width=".9"/>')
            g.append(f'<rect x="{-wv*0.3:.1f}" y="{-h/2:.1f}" width="{wv*0.8:.1f}" height="{h:.1f}" rx="3" fill="url(#{gid})" stroke="#9e8461" stroke-width="1"/>')
        if j < len(sizes) - 1:
            dx0 = -wv / 2 if back else -wv * 0.28
            dw = wv if back else wv * 0.76
            g.append(f'<rect x="{dx0:.1f}" y="{h/2:.1f}" width="{dw:.1f}" height="2.4" rx="1.2" fill="#9fc3d6" opacity=".85"/>')
        g.append('</g>')
        out.append("".join(g))
    (x, y), ang = at(1.0)
    out.append(f'<g transform="translate({cx + x:.1f},{y - 6:.1f}) rotate({ang:.1f})"><path d="M-14,-6 L16,-6 Q14,14 2,26 Q-10,14 -14,-6 Z" fill="url(#{gid})" stroke="#9e8461"/></g>')
    return "".join(out)
b = []
cols = [("Normal curves", "gentle S-shape", None),
        ("Hyperkyphosis", "rounded upper back",
         [(10, 45), (20, 85), (2, 125), (-34, 185), (-12, 250), (12, 300), (2, 345)]),
        ("Hyperlordosis", "swayback low back",
         [(4, 45), (14, 85), (4, 125), (-12, 180), (6, 235), (34, 290), (4, 345)]),
        ("Scoliosis", "sideways curve",
         [(0, 45), (4, 95), (26, 155), (16, 215), (-20, 275), (-6, 315), (0, 345)])]
for i, (t, sub, pts) in enumerate(cols):
    cx = 100 + i * 190
    b.append(f'<rect x="{cx-85}" y="15" width="170" height="365" rx="12" fill="#f7f5f2" stroke="#e3ddd5"/>')
    if pts is None:  # Gray's Anatomy plate (public domain), mirrored to face right like the other panels
        b.append(f'<image href="data/images/wikimedia/gray-111-vertebral-column.png" x="{-(cx + 37)}" y="42" width="74" height="346" transform="scale(-1,1)" preserveAspectRatio="xMidYMid meet"/>')
        b.append(cap(cx + 40, 60, "cervical", 10, anchor="start") + cap(cx + 46, 150, "thoracic", 10, anchor="start") + cap(cx + 32, 290, "lumbar", 10, anchor="start") + cap(cx + 30, 352, "sacrum", 10, anchor="start"))
    else:
        b.append(spine(cx, pts, back=(i == 3), gid=f"vb{i}"))
    b.append(cap(cx - 75, 32, "back view" if i == 3 else "side view, facing right", 10, anchor="start"))
    b.append(lbl(t, cx, 400, anchor="middle", size=14, sub=sub, sdy=18))
b.append(cap(20, 466, "Normal curves panel: Gray's Anatomy (1918), fig. 111, public domain, mirrored and labels removed. Other panels: original drawings.", 11, anchor="start"))
D["asmt-spine-curves"] = svg(780, 478, "\n".join(b), "Spinal curves: normal, hyperkyphosis, hyperlordosis, scoliosis")

# Gait cycle: shaded figures for each event above the timeline (right leg = near leg)
b = [SF_DEFS]
GP = [("Heel strike", 0, dict(nthigh=24, nshin=12, nfoot=18, fthigh=-12, fshin=-28, ffoot=-22, narm=-18, nfore=-5, farm=16, ffore=30, lean=3)),
      ("Foot flat", 120, dict(nthigh=14, nshin=6, fthigh=-16, fshin=-36, ffoot=-40, narm=-12, nfore=0, farm=12, ffore=24, lean=3)),
      ("Midstance", 240, dict(nthigh=0, nshin=0, fthigh=10, fshin=-28, ffoot=-8, narm=2, nfore=6, farm=-2, ffore=4, lean=3)),
      ("Toe-off", 420, dict(nthigh=-20, nshin=-36, nfoot=-32, fthigh=22, fshin=16, ffoot=10, narm=16, nfore=30, farm=-18, ffore=-5, lean=3)),
      ("Mid-swing", 560, dict(nthigh=18, nshin=-24, nfoot=-6, fthigh=-6, fshin=-6, ffoot=0, narm=-14, nfore=0, farm=14, ffore=26, lean=3))]
FL = 290
X0, BW = 70, 700
b.append(f'<line x1="0" y1="{FL}" x2="{X0 + BW + 30}" y2="{FL}" stroke="#cfc6bb" stroke-width="2"/>')
for i, (name, bx, pose) in enumerate(GP):
    fx = X0 + bx * BW / 700 + (14 if i == 0 else 0)
    g, _ = placed(pose, fx, FL, 0.64)
    b.append(g)
    b.append(f'<line x1="{fx:.0f}" y1="300" x2="{fx:.0f}" y2="340" stroke="#555"/>')
    b.append(lbl(name, round(fx), 346, anchor="middle", size=13))
b.append(f'<rect x="{X0}" y="300" width="{BW * 0.6:.0f}" height="26" rx="6" class="acf" fill-opacity=".85"/>')
b.append(f'<rect x="{X0 + BW * 0.6:.0f}" y="300" width="{BW * 0.4:.0f}" height="26" rx="6" fill="#c9b29d"/>')
b.append(lbl("Stance phase (about 60%): foot on the ground", X0, 400, anchor="start", size=14))
b.append(lbl("Swing phase (about 40%): foot moving forward", X0 + 420, 400, anchor="start", size=14))
b.append(cap(X0, 440, "Shaded leg = right leg. Observe from the front, back and side. Antalgic gait (a limp) shortens stance on the painful side.", anchor="start"))
b.append(cap(X0, 460, "Trendelenburg gait: the pelvis drops on the swing side, usually from weak hip abductors (gluteus medius).", anchor="start"))
D["asmt-gait"] = svg(860, 475, "\n".join(b), "The gait cycle")

# Range of motion types
b = []
cols = [("Active", "Client moves the joint alone", "Shows functional range (what the client can do)"),
        ("Passive", "Therapist moves it; client relaxed", "Shows inert tissue (ligament, capsule) and end feel"),
        ("Resisted", "Client pushes; therapist holds still", "Shows contractile tissue (muscle, tendon) and strength")]
for i, (t, how, what) in enumerate(cols):
    x = 15 + i * 255
    b.append(f'<rect x="{x}" y="15" width="240" height="250" rx="12" fill="#f7f5f2" stroke="#e3ddd5"/>')
    ox, oy = x + 70, 175
    b.append(f'<line x1="{ox}" y1="{oy-70}" x2="{ox}" y2="{oy}" stroke="{SKIN}" stroke-width="16" stroke-linecap="round"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+70}" y2="{oy-50}" stroke="{SKIN}" stroke-width="14" stroke-linecap="round"/>')
    b.append(f'<circle cx="{ox}" cy="{oy}" r="8" fill="#c9b29d"/>')
    if i == 0:
        b.append(arc_arrow(ox, oy, 60, -10, -60))
    elif i == 1:
        b.append(f'<path d="M{ox+60},{oy-70} q22,-6 30,14 l0,26 q-8,10 -26,4 z" fill="#8fb3c9"/>')
        b.append(arc_arrow(ox, oy, 60, -10, -60))
    else:
        b.append(f'<path d="M{ox+68},{oy-86} q22,-6 30,14 l0,26 q-8,10 -26,4 z" fill="#8fb3c9"/>')
        b.append(arrow(ox + 40, oy - 20, ox + 62, oy - 44) + arrow(ox + 112, oy - 92, ox + 92, oy - 70, cls="ac"))
    b.append(lbl(t, x + 20, 40, anchor="start", size=16, sub=how, sdy=22))
    b.append(cap(x + 20, 205, what.split(" (")[0] if len(what) > 40 else what, 12, anchor="start"))
    if "(" in what:
        b.append(cap(x + 20, 223, "(" + what.split(" (")[1], 12, anchor="start"))
b.append(cap(15, 290, "Blue hand = the therapist. If a movement reproduces the client's pain, the tissues it loads are likely involved.", anchor="start"))
D["asmt-rom"] = svg(790, 305, "\n".join(b), "Active, passive and resisted range of motion")

# ---- Batch 2b: Ethics ----
# Boundary types around the therapeutic relationship
b = []
b.append('<circle cx="390" cy="230" r="78" class="acf" fill-opacity=".14"/><circle cx="390" cy="230" r="78" fill="none" class="acs" stroke-width="2"/>')
b.append(cap(390, 225, "Therapeutic", 15, weight="700", fill="#222") + cap(390, 245, "relationship", 15, weight="700", fill="#222"))
items = [("Physical", "touch, draping, personal space", 390, 52, "middle"),
         ("Emotional", "listen; don't counsel or overshare", 640, 150, "start"),
         ("Sexual", "never, in any form", 600, 370, "start"),
         ("Financial", "fees set in advance; no gifts to influence", 240, 370, "end"),
         ("Informational", "confidentiality; ask only what's relevant", 210, 150, "end")]
import math
for t, sub, x, y, an in items:
    b.append(f'<line x1="390" y1="230" x2="{x}" y2="{y}" stroke="#bbb" stroke-dasharray="4 4"/>')
for t, sub, x, y, an in items:
    b.append(lbl(t, x, y, anchor=an, size=15, sub=sub, sdx=(10 if an == "start" else -10 if an == "end" else 0), sdy=(22 if an != "middle" else 20)))
b.append(cap(20, 440, "The therapist holds more power in the relationship, so keeping every boundary is the therapist's job.", anchor="start"))
D["eth-boundaries"] = svg(960, 455, "\n".join(b), "Types of professional boundaries", dx=80)

# Power differential and transference
b = []
b.append('<rect x="80" y="250" width="140" height="60" rx="8" fill="#e8e2da"/>')
b.append(f'<circle cx="150" cy="120" r="24" fill="{SKIN}"/><rect x="120" y="148" width="60" height="100" rx="18" class="acf"/>')
b.append(f'<circle cx="610" cy="200" r="24" fill="{SKIN}"/><rect x="580" y="228" width="60" height="82" rx="18" fill="#9bb7c9"/>')
b.append('<line x1="20" y1="310" x2="740" y2="310" stroke="#ccc"/>')
b.append(lbl("Therapist", 150, 32, anchor="middle", size=15, sub="more power; responsible for boundaries", sdy=20))
b.append(lbl("Client", 610, 112, anchor="middle", size=15, sub="vulnerable: undressed, trusting", sdy=20))
b.append('<path d="M580,205 C480,150 300,140 200,160" fill="none" stroke="#2b59c3" stroke-width="3"/><path d="M200,160 l13,-8 l-1,15 z" fill="#2b59c3"/>')
b.append('<path d="M190,215 C300,260 470,265 572,255" fill="none" class="acs" stroke-width="3"/><path d="M572,255 l-13,-7 l2,14 z" class="acf"/>')
b.append(lbl("Transference", 390, 76, anchor="middle", size=14, sub="client projects feelings onto the therapist", sdy=20))
b.append(lbl("Countertransference", 390, 268, anchor="middle", size=14, sub="therapist's own feelings affect the relationship", sdy=20))
b.append(cap(20, 360, "Both are normal. Recognize them, stay professional and non-judgmental, and never act on them.", anchor="start"))
D["eth-transference"] = svg(760, 375, "\n".join(b), "Power differential, transference and countertransference")

# Scope-of-practice decision flow
b = []
def node(x, y, w, h, text, sub=None, fill="#f7f5f2"):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="#d9d2c8"/>'
            + lbl(text, x + w / 2, y + 26, anchor="middle", size=14, sub=sub, sdy=20).replace(f'y="{y+26+20+4}"', f'y="{y+48}"'))
b.append(node(250, 15, 300, 70, "Client request or finding", "a technique, advice, or a symptom"))
b.append(node(230, 120, 340, 80, "Is it within your scope, training and state law?", "and safe for this client today?"))
b.append(node(20, 250, 330, 90, "Yes: proceed", "informed consent, check in, document", fill="#e3f1e8"))
b.append(node(450, 250, 330, 90, "No or unsure: don't do it", "explain kindly and refer to a provider", fill="#f6e1df"))
b += [arrow(400, 86, 400, 116), arrow(300, 202, 200, 246), arrow(500, 202, 600, 246)]
b.append(cap(400, 372, "Massage therapists don't diagnose. Scope differs by state, so check your board's rules, and refer when a client needs more than massage.", 12))
D["eth-scope-flow"] = svg(800, 385, "\n".join(b), "Scope of practice decision")

# Confidentiality
b = []
b.append('<rect x="290" y="20" width="220" height="80" rx="12" class="acf" fill-opacity=".14" stroke="#999"/>')
b.append(cap(400, 55, "Client information", 16, weight="700", fill="#222") + cap(400, 78, "identity, health history, notes", 12))
b.append(cap(400, 128, "Kept private, in conversation, records and advertising, unless:", 14, weight="600", fill="#333"))
for i, (t, sub) in enumerate([("The client asks in writing", "a signed release names who gets what"),
                               ("It is medically necessary", "e.g. emergency care"),
                               ("The law requires it", "e.g. a court order, mandated reports")]):
    x = 20 + i * 260
    b.append(f'<rect x="{x}" y="165" width="240" height="90" rx="12" fill="#f7f5f2" stroke="#e3ddd5"/>')
    b.append(lbl(t, x + 120, 195, anchor="middle", size=14, sub=sub, sdy=24).replace('y="219"', 'y="221"'))
    b.append(arrow(400, 138, x + 120, 162, w=2))
b.append(lbl("Records: store securely; NCBTMB says keep at least 4 years, then dispose securely", 20, 290, anchor="start", size=13))
b.append(lbl("HIPAA applies only to covered entities, such as providers who bill health plans electronically", 20, 320, anchor="start", size=13))
D["eth-confidentiality"] = svg(800, 340, "\n".join(b), "Confidentiality and its exceptions")

# ---------------------------------------------------------------------------
# Animated, stepped diagrams. Each has a unique root class (an-xx) so its CSS
# doesn't leak into other inline SVGs on the page. Motion only runs when the
# reader hasn't asked for reduced motion; static arcs/arrows carry the meaning.
RM = "@media (prefers-reduced-motion:no-preference){%s}"

# Sliding filament model
ACT, MYO = "#2b8a8a", "#b5562b"
def actin(x0, x1, y):
    """Thin filament: two twisted strands of globular actin."""
    out = []
    n = int((x1 - x0) / 5)
    for i in range(n + 1):
        x = x0 + i * (x1 - x0) / n
        import math
        dy = 2.2 * math.sin(i * 0.9)
        out.append(f'<circle cx="{x:.1f}" cy="{y + dy:.1f}" r="2.6" fill="url(#sf-ac)"/>')
        out.append(f'<circle cx="{x + 2.5:.1f}" cy="{y - dy:.1f}" r="2.6" fill="url(#sf-ac2)"/>')
    return "".join(out)
def zgroup(cls, zx, x0, x1, lab):
    zig = " ".join(f"{zx + (5 if i % 2 else -5)},{160 + i * 10}" for i in range(14))
    g = [f'<g class="{cls}">', f'<polyline points="{zig}" fill="none" stroke="#3a3a3a" stroke-width="5" stroke-linejoin="round"/>']
    for y in (180, 210, 240, 270):
        g.append(actin(x0, x1, y))
    g.append(lab)
    g.append('</g>')
    return "".join(g)
b = ['<defs><radialGradient id="sf-ac" cx=".35" cy=".35"><stop offset="0" stop-color="#9fe0d8"/><stop offset="1" stop-color="#1f7a73"/></radialGradient>'
     '<radialGradient id="sf-ac2" cx=".35" cy=".35"><stop offset="0" stop-color="#b9ece5"/><stop offset="1" stop-color="#2b8f86"/></radialGradient>'
     '<linearGradient id="sf-my" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e59a72"/><stop offset=".5" stop-color="#b5562b"/><stop offset="1" stop-color="#7d3517"/></linearGradient>'
     '<radialGradient id="sf-bg" cx=".5" cy=".5" r=".75"><stop offset="0" stop-color="#fbf3ec"/><stop offset="1" stop-color="#ead9ca"/></radialGradient></defs>',
     '<rect x="100" y="150" width="600" height="150" rx="10" fill="url(#sf-bg)"/>']
b.append('<line x1="400" y1="168" x2="400" y2="282" stroke="#777" stroke-width="2" stroke-dasharray="4 4"/>')
for y in (195, 225, 255):
    b.append(f'<rect x="250" y="{y - 5}" width="300" height="10" rx="5" fill="url(#sf-my)"/>')
xb = ['<g class="s3 sf-xb">']
for y in (195, 225, 255):
    for x in list(range(262, 380, 22)) + list(range(428, 545, 22)):
        lean = 7 if x < 400 else -7
        for sgn in (-1, 1):
            xb.append(f'<g><line x1="{x}" y1="{y+5*sgn}" x2="{x+lean*0.6:.1f}" y2="{y+9*sgn}" stroke="#9c4521" stroke-width="2"/>'
                      f'<ellipse cx="{x+lean:.1f}" cy="{y+11*sgn}" rx="3.6" ry="2.4" fill="#d9774a" stroke="#7d3517" stroke-width=".8"/></g>')
xb.append('</g>')
b.append("".join(xb))
b.append(zgroup("sf-l", 120, 126, 330, lbl("Z line", 120, 135, anchor="start") + lbl("Actin (thin filament)", 190, 365, 190, 272, anchor="start")))
b.append(zgroup("sf-r", 680, 470, 674, ""))
b.append('<g class="s2">' + "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="#e3b505" stroke="#8a6d00"/>' for x, y in
         [(160, 160), (210, 290), (300, 165), (350, 290), (450, 162), (520, 292), (600, 160), (640, 290), (380, 120), (420, 125)]) +
         cap(560, 125, "Ca++ released", 13, weight="600", fill="#8a6d00") + '</g>')
b.append('<g stroke="#333" stroke-width="1.5"><line x1="250" y1="146" x2="550" y2="146"/><line x1="250" y1="140" x2="250" y2="152"/><line x1="550" y1="140" x2="550" y2="152"/></g>')
b.append(lbl("A band: same width when contracted", 250, 100, 300, 146, anchor="start"))
b.append(lbl("M line", 400, 320, 400, 282, anchor="start"))
b.append(lbl("Myosin (thick filament)", 560, 340, 540, 257, anchor="start"))
b.append(cap(400, 400, "One sarcomere, the unit between two Z lines. In contraction the Z lines move closer and the I band and H zone shrink.", 12))
css = (".an-sf .sf-l,.an-sf .sf-r{transition:transform 1.6s ease-in-out}.an-sf.st4 .sf-l{transform:translateX(64px)}.an-sf.st4 .sf-r{transform:translateX(-64px)}"
       + RM % ".an-sf.st3 .sf-xb g{animation:sfx .9s ease-in-out infinite;transform-box:fill-box;transform-origin:center}@keyframes sfx{50%{transform:rotate(25deg)}}")
D["ap-sliding-filament"] = svg(800, 420, "\n".join(b), "Sliding filament model of muscle contraction", steps=4, css=css, cls="an-sf")

# Movement in the three planes
ARM = "#c9a58a"
b = []
b.append('<rect x="20" y="20" width="270" height="310" rx="14" class="pl1"/>')
b.append('<g class="s2"><rect x="315" y="20" width="270" height="310" rx="14" class="pl2"/></g>')
b.append('<g class="s3"><rect x="610" y="20" width="270" height="310" rx="14" class="pl3"/></g>')
# side view, facing right
p1 = [cap(155, 45, "Side view, facing right", 12),
      f'<circle cx="150" cy="88" r="20" fill="{SKIN}"/><circle cx="170" cy="86" r="5" fill="{SKIN}"/>',
      f'<line x1="150" y1="112" x2="150" y2="215" stroke="{SKIN}" stroke-width="30" stroke-linecap="round"/>',
      f'<line x1="150" y1="215" x2="148" y2="310" stroke="{SKIN}" stroke-width="22" stroke-linecap="round"/>',
      f'<line x1="150" y1="122" x2="232" y2="70" stroke="{ARM}" stroke-width="12" stroke-linecap="round" stroke-dasharray="3 5" opacity=".7"/>',
      arc_arrow(150, 122, 98, 95, -25, w=2),
      f'<g class="pm-a1"><line x1="150" y1="122" x2="150" y2="205" stroke="{ARM}" stroke-width="13" stroke-linecap="round"/></g>']
b.append("".join(p1))
p2 = ['<g class="s2">', cap(450, 45, "Front view", 12),
      f'<circle cx="450" cy="88" r="20" fill="{SKIN}"/>',
      f'<rect x="423" y="110" width="54" height="105" rx="14" fill="{SKIN}"/>',
      f'<line x1="438" y1="212" x2="434" y2="310" stroke="{SKIN}" stroke-width="18" stroke-linecap="round"/><line x1="462" y1="212" x2="466" y2="310" stroke="{SKIN}" stroke-width="18" stroke-linecap="round"/>',
      f'<line x1="424" y1="122" x2="416" y2="205" stroke="{ARM}" stroke-width="12" stroke-linecap="round"/>',
      f'<line x1="477" y1="122" x2="555" y2="70" stroke="{ARM}" stroke-width="12" stroke-linecap="round" stroke-dasharray="3 5" opacity=".7"/>',
      arc_arrow(477, 122, 92, 92, -32, w=2),
      f'<g class="pm-a2"><line x1="477" y1="122" x2="484" y2="205" stroke="{ARM}" stroke-width="12" stroke-linecap="round"/></g>', '</g>']
b.append("".join(p2))
p3 = ['<g class="s3">', cap(745, 45, "Top view (looking down)", 12),
      arc_arrow(745, 185, 98, 70, 125, w=2), arc_arrow(745, 185, 98, 110, 55, w=2),
      '<g class="pm-a3">', f'<ellipse cx="745" cy="185" rx="70" ry="24" fill="{SKIN}"/>',
      f'<circle cx="745" cy="185" r="24" fill="#dcc3ad"/><path d="M737,206 L745,222 L753,206 Z" fill="#dcc3ad"/>', '</g>',
      cap(745, 290, "nose points forward (anterior)", 11), '</g>']
b.append("".join(p3))
b.append(lbl("Sagittal plane", 155, 350, anchor="middle", size=14, sub="flexion and extension"))
b.append('<g class="s2">' + lbl("Frontal (coronal) plane", 450, 350, anchor="middle", size=14, sub="abduction and adduction") + '</g>')
b.append('<g class="s3">' + lbl("Transverse plane", 745, 350, anchor="middle", size=14, sub="rotation") + '</g>')
b.append(cap(450, 418, "In each view the page is the plane: the limb moves flat along it, turning about an axis that points out of the page.", 12))
css = RM % (".an-pm .pm-a1{transform-origin:150px 122px;animation:pm1 4s ease-in-out infinite}@keyframes pm1{40%{transform:rotate(-115deg)}70%{transform:rotate(25deg)}}"
            ".an-pm .pm-a2{transform-origin:477px 122px;animation:pm2 4s ease-in-out infinite}@keyframes pm2{45%{transform:rotate(-125deg)}}"
            ".an-pm .pm-a3{transform-origin:745px 185px;animation:pm3 4s ease-in-out infinite}@keyframes pm3{25%{transform:rotate(35deg)}75%{transform:rotate(-35deg)}}")
D["kin-planes-motion"] = svg(900, 430, "\n".join(b), "Movements in the three body planes", steps=3, css=css, cls="an-pm")

# Tissue healing phases
b = []
b.append('<defs><linearGradient id="hp-ep" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9ae8e"/><stop offset="1" stop-color="#ecc9ad"/></linearGradient>'
         '<linearGradient id="hp-de" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4d9c8"/><stop offset="1" stop-color="#f7e9dd"/></linearGradient></defs>')
b.append('<rect x="40" y="60" width="820" height="40" fill="url(#hp-ep)"/><rect x="40" y="100" width="820" height="110" fill="url(#hp-de)"/>')
b.append('<path d="M40,60 ' + " ".join(f"Q{45+i*20},{56 if i%2 else 64} {50+i*20},60" for i in range(41)) + '" fill="none" stroke="#c28f6d" stroke-width="1.5"/>')
for hx in (130, 250, 650, 830):
    b.append(f'<path d="M{hx},64 q-4,50 6,96" fill="none" stroke="#6b4a36" stroke-width="2"/><ellipse cx="{hx+6}" cy="162" rx="7" ry="10" fill="#e8c2a7" stroke="#c28f6d"/>')
for vx in (200, 340, 560, 720):
    b.append(f'<path d="M{vx-30},190 q30,-22 60,0" fill="none" stroke="#c0392b" stroke-width="2.5" opacity=".6"/>')
b.append(cap(52, 85, "Epidermis", 12, anchor="start") + cap(52, 125, "Dermis", 12, anchor="start"))
GAP = "M400,60 L500,60 L470,170 L430,170 Z"
b.append(f'<path d="{GAP}" fill="#fff" stroke="#c9a68a"/>')
b.append(f'<g class="hp-clot"><path d="M400,60 L500,60 L488,105 L412,105 Z" fill="#a52a2a" opacity=".85"/>{cap(560, 48, "clot", 12, fill="#a52a2a")}</g>')
b.append('<g class="s2 hp-inf"><ellipse cx="450" cy="115" rx="150" ry="80" fill="#e53935" opacity=".16"/>'
         + "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="#fff" stroke="#5c6bc0" stroke-width="2"/>' for x, y in [(430, 120), (455, 140), (470, 115), (445, 158)])
         + cap(640, 48, "swelling, redness, heat; white cells clear debris", 12, fill="#b3261e") + '</g>')
b.append('<g class="s3 hp-gran"><path d="M410,100 L490,100 L470,170 L430,170 Z" fill="#e88aa0"/>'
         '<path d="M425,160 q12,-40 25,0 q12,-40 25,0" fill="none" stroke="#b3261e" stroke-width="2"/>'
         '<path d="M403,72 L428,72 M472,72 L497,72" stroke="#d1a387" stroke-width="10"/>'
         + cap(640, 48, "granulation tissue, new vessels, new skin", 12, fill="#a8325a") + '</g>')
b.append('<g class="s4"><path d="M400,60 L500,60 L470,170 L430,170 Z" fill="#efe3d8" stroke="#c9a68a"/>'
         + "".join(f'<line x1="{405+i*4}" y1="{66+i*10}" x2="{495-i*4}" y2="{66+i*10}" stroke="#b9967a" stroke-width="2"/>' for i in range(10))
         + '</g>')
b.append('<g class="s4">' + lbl("Scar: collagen reorganised along lines of stress", 500, 140, anchor="start") + '</g>')
phases = [("Hemostasis", "immediately: a clot forms"), ("Inflammation", "within hours, first days"),
          ("Proliferation", "from ~day 3 to 10, weeks"), ("Remodeling", "from ~day 21, up to 1 year")]
for i, (t, sub) in enumerate(phases):
    x = 40 + i * 207
    st = f' class="s{i+1}"' if i else ''
    b.append(f'<rect x="{x}" y="250" width="195" height="90" rx="10" fill="#f7f5f2" stroke="#d9d2c8"/>')
    b.append(f'<g{st}><rect x="{x}" y="250" width="195" height="90" rx="10" class="acf" fill-opacity=".18" stroke="none"/></g>')
    b.append(lbl(t, x + 97, 272, anchor="middle", size=14, sub=sub, sdy=22))
    if i < 3: b.append(arrow(x + 197, 295, x + 205, 295, w=2))
b.append(cap(450, 375, "The phases overlap. At 3 months a scar has only about 80% of the original tissue's strength.", 12))
css = ".an-hp .hp-clot,.an-hp .hp-inf,.an-hp .hp-gran{transition:opacity .6s}.an-hp.st3 .hp-clot{opacity:0}.an-hp.st4 .hp-inf,.an-hp.st4 .hp-gran{opacity:0}" + \
      RM % ".an-hp.st2:not(.st3) .hp-inf ellipse{animation:hpi 1.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}@keyframes hpi{50%{transform:scale(1.08)}}"
D["path-healing-phases"] = svg(900, 395, "\n".join(b), "Phases of tissue healing", steps=4, css=css, cls="an-hp")

# Lymph flow
LY = "#2e8b57"
b = ['<defs><linearGradient id="lf-grad" gradientUnits="userSpaceOnUse" x1="40" y1="0" x2="390" y2="0"><stop offset="0" stop-color="#c0392b"/><stop offset="1" stop-color="#3b5fa8"/></linearGradient>'
     '<radialGradient id="lf-cell" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#fbf1e6"/><stop offset="1" stop-color="#e8d3bd"/></radialGradient>'
     '<linearGradient id="lf-tube" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".55"/><stop offset=".5" stop-color="#ffffff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".18"/></linearGradient>'
     '<radialGradient id="lf-node" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="#c8e6c9"/><stop offset="1" stop-color="#6fb27a"/></radialGradient></defs>']
b.append('<path d="M40,110 L390,110" stroke="url(#lf-grad)" stroke-width="26" stroke-linecap="round"/><rect x="28" y="97" width="374" height="26" rx="13" fill="url(#lf-tube)"/>'
         + "".join(f'<ellipse cx="{x}" cy="110" rx="6" ry="4" fill="#e57373" stroke="#9a2a2a" stroke-width=".6" opacity=".9"/>' for x in (70, 120, 175, 230, 290, 345)))
for x in (70, 150, 230, 310):
    b.append(f'<rect x="{x}" y="160" width="58" height="44" rx="16" fill="url(#lf-cell)" stroke="#d2bba3"/><ellipse cx="{x+29}" cy="182" rx="9" ry="7" fill="#b48fb5" opacity=".75"/>')
b.append('<g class="lf-fl">' + "".join(f'<circle cx="{x}" cy="{136}" r="4" fill="#4aa3df"/>' for x in (95, 140, 185, 250, 295, 345)) + '</g>')
b.append(lbl("Blood capillary", 215, 60, 215, 98, anchor="start"))
b.append(lbl("Interstitial fluid", 410, 150, 360, 140, anchor="start"))
b.append('<g class="s2"><path d="M75,262 a18,18 0 0 1 0,-36 L390,226 L390,262 Z" fill="#d6efe0" stroke="' + LY + '" stroke-width="3"/>'
         + '<g class="lf-in">' + "".join(f'<circle cx="{x}" cy="{214}" r="4" fill="#4aa3df"/>' for x in (110, 175, 245, 320)) + '</g>'
         + lbl("Lymphatic capillary (open-ended, overlapping cells)", 120, 300, 120, 262, anchor="start") + '</g>')
VES = "M390,244 C470,244 470,250 520,250 C560,250 560,250 590,250"
b.append(f'<g class="s3"><path d="{VES}" fill="none" stroke="{LY}" stroke-width="14" stroke-linecap="round" opacity=".35"/>'
         + "".join(f'<path d="M{x},238 L{x+10},250 L{x},262" fill="none" stroke="{LY}" stroke-width="3"/>' for x in (430, 500))
         + f'<path class="lf-d1" d="{VES}" fill="none" stroke="{LY}" stroke-width="6" stroke-linecap="round" stroke-dasharray="1 14"/>'
         + f'<ellipse cx="625" cy="250" rx="40" ry="26" fill="url(#lf-node)" stroke="{LY}" stroke-width="3"/><path d="M640,232 q-14,18 0,36" fill="none" stroke="{LY}" stroke-width="2"/>'
         + lbl("Valve", 500, 300, 505, 262, anchor="start") + lbl("Lymph node (filters lymph)", 625, 330, 625, 276, anchor="middle") + '</g>')
DUCT = "M665,250 C720,250 740,200 760,96"
b.append('<g class="s4"><path d="M600,82 L880,82" stroke="#3b5fa8" stroke-width="26" stroke-linecap="round"/><rect x="587" y="69" width="306" height="26" rx="13" fill="url(#lf-tube)"/>'
         + f'<path d="{DUCT}" fill="none" stroke="{LY}" stroke-width="12" stroke-linecap="round" opacity=".35"/>'
         + f'<path class="lf-d2" d="{DUCT}" fill="none" stroke="{LY}" stroke-width="6" stroke-linecap="round" stroke-dasharray="1 14"/>'
         + lbl("Subclavian vein", 840, 40, 840, 70, anchor="end") + cap(790, 180, "thoracic duct (left) or", 12, anchor="start") + cap(790, 196, "right lymphatic duct", 12, anchor="start") + '</g>')
b.append(cap(450, 385, "Lymph moves one way, toward the heart. The right lymphatic duct drains the right head, chest and arm; the thoracic duct drains the rest.", 12))
css = RM % (".an-lf .lf-fl circle{animation:lff 2.2s linear infinite}@keyframes lff{from{transform:translateY(0);opacity:1}to{transform:translateY(16px);opacity:0}}"
            ".an-lf .lf-in circle{animation:lfi 2.2s linear infinite}@keyframes lfi{from{transform:translateY(-6px);opacity:0}50%{opacity:1}to{transform:translateY(18px);opacity:0}}"
            ".an-lf .lf-d1,.an-lf .lf-d2{animation:lfd 1s linear infinite}@keyframes lfd{to{stroke-dashoffset:-15}}")
D["ap-lymph-flow"] = svg(900, 400, "\n".join(b), "How lymph flows back to the blood", steps=4, css=css, cls="an-lf")

# Stretch reflex arc
SEN, MOT = "#2b59c3", "#d9772b"
b = []
b.append('<defs><radialGradient id="ra-wm" cx=".5" cy=".45" r=".6"><stop offset="0" stop-color="#fbf7f1"/><stop offset="1" stop-color="#e6d9c8"/></radialGradient>'
         '<radialGradient id="ra-gm" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#cdbcd9"/><stop offset="1" stop-color="#a893bb"/></radialGradient>'
         '<linearGradient id="ra-leg" gradientUnits="userSpaceOnUse" x1="0" y1="295" x2="0" y2="365"><stop offset="0" stop-color="#f1dcc8"/><stop offset=".6" stop-color="#e2c3a7"/><stop offset="1" stop-color="#c49a7c"/></linearGradient>'
         '<linearGradient id="ra-shin" gradientUnits="userSpaceOnUse" x1="370" y1="0" x2="440" y2="0"><stop offset="0" stop-color="#c79f80"/><stop offset=".5" stop-color="#efd8c3"/><stop offset="1" stop-color="#c49a7c"/></linearGradient>'
         '<radialGradient id="ra-mu" cx=".5" cy=".4" r=".7"><stop offset="0" stop-color="#d98b78"/><stop offset="1" stop-color="#a24a3a"/></radialGradient>'
         '<clipPath id="ra-mc"><ellipse cx="225" cy="322" rx="125" ry="30"/></clipPath></defs>')
b.append('<ellipse cx="730" cy="160" rx="115" ry="85" fill="url(#ra-wm)" stroke="#b8aa9a" stroke-width="2"/>')
b.append('<path d="M730,110 C700,80 660,80 660,110 C660,135 700,140 712,160 C700,180 655,190 660,215 C665,240 705,232 730,205 C755,232 795,240 800,215 C805,190 760,180 748,160 C760,140 800,135 800,110 C800,80 760,80 730,110 Z" fill="url(#ra-gm)" stroke="#8f78a6"/><circle cx="730" cy="160" r="4" fill="#fff" stroke="#a593b8"/>')
b.append(cap(730, 62, "Spinal cord (cross-section)", 12) + cap(860, 105, "dorsal", 11) + cap(860, 225, "ventral", 11))
b.append('<path d="M80,330 L380,330" stroke="url(#ra-leg)" stroke-width="70" stroke-linecap="round"/>')
b.append('<ellipse cx="225" cy="322" rx="125" ry="30" fill="url(#ra-mu)"/>')
b.append('<g clip-path="url(#ra-mc)" stroke="#8c3a2c" stroke-width=".8" opacity=".55">' + "".join(f'<path d="M95,{300+i*4} Q225,{296+i*4} 355,{300+i*4}" fill="none"/>' for i in range(12)) + '</g>')
b.append('<ellipse cx="225" cy="322" rx="30" ry="8" fill="#f1d28a" stroke="#8a6d00"/>')
b.append(f'<g class="ra-leg"><path d="M392,340 L420,450" stroke="url(#ra-shin)" stroke-width="56" stroke-linecap="round"/></g>')
b.append('<path d="M350,318 L392,330" stroke="#e8e0d6" stroke-width="8" stroke-linecap="round"/>')
b.append('<g class="ra-ham"><path d="M455,262 L420,300" stroke="#555" stroke-width="6" stroke-linecap="round"/><rect x="402" y="290" width="34" height="18" rx="5" fill="#666" transform="rotate(-42 419 299)"/></g>')
SP = "M232,316 C300,200 470,90 590,95 C640,97 670,110 690,130"
MP = "M720,210 C690,280 560,330 450,320 C390,315 330,310 290,322"
b.append(f'<g class="s2"><path d="{SP}" fill="none" stroke="{SEN}" stroke-width="4"/><ellipse cx="590" cy="95" rx="18" ry="11" fill="#f1d28a" stroke="#8a6d00"/>'
         f'<path class="ra-p" d="{SP}" pathLength="100" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-dasharray="4 120"/></g>')
b.append(f'<g class="s3"><circle cx="705" cy="172" r="7" fill="#7b5ea7"/><path d="M690,130 L703,166" stroke="{SEN}" stroke-width="4"/><path d="M709,178 L720,205" stroke="{MOT}" stroke-width="4"/><circle cx="722" cy="208" r="9" fill="{MOT}"/></g>')
b.append(f'<g class="s4"><path d="{MP}" fill="none" stroke="{MOT}" stroke-width="4"/>'
         f'<path class="ra-p2" d="{MP}" pathLength="100" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-dasharray="4 120"/>'
         + arc_arrow(392, 340, 120, 100, 65, w=2) + '</g>')
b.append(lbl("Muscle spindle (senses stretch)", 225, 400, 225, 330, anchor="middle"))
b.append(lbl("Patellar tendon", 480, 350, 385, 330, anchor="start"))
b.append('<g class="s2">' + lbl("Sensory neuron (afferent)", 330, 160, 345, 205, anchor="end") + lbl("Dorsal root ganglion", 560, 40, 588, 85, anchor="end") + '</g>')
b.append('<g class="s3">' + lbl("Synapse", 870, 160, 712, 172, anchor="start") + '</g>')
b.append('<g class="s4">' + lbl("Motor neuron (efferent)", 560, 300, 560, 318, anchor="start") + lbl("Quadriceps (effector)", 40, 255, 120, 300, anchor="start") + '</g>')
css = RM % (".an-ra .ra-p,.an-ra .ra-p2{animation:rap 1.6s linear infinite}@keyframes rap{from{stroke-dashoffset:4}to{stroke-dashoffset:-100}}"
            ".an-ra .ra-ham{transform-origin:455px 262px;animation:rah 1.6s ease-in-out infinite}@keyframes rah{0%,30%,100%{transform:rotate(-20deg)}15%{transform:rotate(0)}}"
            ".an-ra.st4 .ra-leg{transform-origin:392px 340px;animation:ral 1.6s ease-in-out infinite}@keyframes ral{0%,55%,100%{transform:rotate(0)}75%{transform:rotate(-22deg)}}")
D["kin-reflex-arc"] = svg(950, 440, "\n".join(b), "Stretch (deep tendon) reflex arc", steps=4, css=css, cls="an-ra")

# Diagrams the illustrator agent has redrawn in a realistic style are maintained
# by hand (see docs/agents/illustrator.md); never overwrite them from here.
import json
_reg = Path(__file__).resolve().parent.parent / "data" / "diagrams.json"
KEEP = {d["id"] for d in json.loads(_reg.read_text(encoding="utf-8"))["diagrams"]
        if d.get("style") == "realistic"} if _reg.exists() else set()
written = 0
for k, v in D.items():
    if k in KEEP:
        continue
    (OUT / f"{k}.svg").write_text(v, encoding="utf-8")
    written += 1
print("wrote", written, "skipped (realistic, hand-maintained):", len(KEEP & set(D)))
