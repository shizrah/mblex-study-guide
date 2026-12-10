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

def svg(w, h, body, title, dx=0):
    if dx: body = f'<g transform="translate({dx},0)">{body}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="&apos;Source Sans 3&apos;, Arial, Helvetica, sans-serif" font-size="13">\n'
            f'<title>{title}</title>\n<style>{STYLE}</style>\n<rect class="bg" width="{w}" height="{h}" fill="#fff"/>\n{body}\n</svg>\n')

def lbl(text, tx, ty, px=None, py=None, anchor="start", size=13, sub=None, sdx=0, sdy=22):
    """Label group: optional leader line from (px,py) to the dot at (tx,ty), text beside the dot."""
    dx = 10 if anchor == "start" else -10 if anchor == "end" else 0
    dy = 0 if anchor != "middle" else 20
    line = f'<line x1="{px}" y1="{py}" x2="{tx}" y2="{ty}" stroke="#555" stroke-width="1.2"/>' if px is not None else ""
    return (f'<g class="lbl" data-label="{text}">{line}<circle class="dot" cx="{tx}" cy="{ty}" r="6"/>'
            f'<text x="{tx+dx}" y="{ty+dy+4}" text-anchor="{anchor}" font-size="{size}">{text}</text>'
            + (f'<text class="sub" x="{tx+dx+sdx}" y="{ty+dy+4+sdy}" text-anchor="{anchor}" font-size="12" font-weight="400" fill="#555">{sub}</text>' if sub else '') + '</g>')

def figure(cx=200, top=30, s=1.0, back=False):
    """Simple original human figure in anatomical position (front or back view)."""
    def X(x): return cx + (x - 200) * s
    def Y(y): return top + (y - 30) * s
    p = []
    p.append(f'<ellipse cx="{X(200)}" cy="{Y(52)}" rx="{22*s}" ry="{26*s}" fill="{SKIN}"/>')
    p.append(f'<rect x="{X(191)}" y="{Y(74)}" width="{18*s}" height="{18*s}" fill="{SKIN}"/>')
    p.append(f'<path d="M{X(152)},{Y(96)} Q{X(200)},{Y(84)} {X(248)},{Y(96)} L{X(242)},{Y(170)} Q{X(238)},{Y(200)} {X(246)},{Y(232)} L{X(154)},{Y(232)} Q{X(162)},{Y(200)} {X(158)},{Y(170)} Z" fill="{SKIN}"/>')
    for sg in (-1, 1):
        def M(x): return X(200 + sg * (x - 200))
        p.append(f'<polyline points="{M(160)},{Y(104)} {M(142)},{Y(178)} {M(134)},{Y(246)}" fill="none" stroke="{SKIN}" stroke-width="{19*s}" stroke-linecap="round" stroke-linejoin="round"/>')
        p.append(f'<ellipse cx="{M(132)}" cy="{Y(262)}" rx="{9*s}" ry="{14*s}" fill="{SKIN}"/>')
        p.append(f'<polyline points="{M(178)},{Y(226)} {M(174)},{Y(318)} {M(172)},{Y(392)}" fill="none" stroke="{SKIN}" stroke-width="{28*s}" stroke-linecap="round" stroke-linejoin="round"/>')
        p.append(f'<ellipse cx="{M(169 if not back else 174)}" cy="{Y(404)}" rx="{14*s}" ry="{7*s}" fill="{SKIN}"/>')
    if back:
        p.append(f'<line x1="{X(200)}" y1="{Y(96)}" x2="{X(200)}" y2="{Y(226)}" stroke="#c9b29d" stroke-width="{2*s}" stroke-dasharray="{3*s} {4*s}"/>')
    else:
        p.append(f'<circle cx="{X(192)}" cy="{Y(48)}" r="{2*s}" fill="#8a7563"/><circle cx="{X(208)}" cy="{Y(48)}" r="{2*s}" fill="#8a7563"/>')
    return "\n".join(p)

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

# 2. Planes
b = [figure(200, 40)]
b.append('<path class="pl1" d="M150,20 L250,60 L250,470 L150,430 Z"/>')  # sagittal (perspective)
b.append('<path class="pl2" d="M110,40 L290,40 L290,450 L110,450 Z"/>')  # frontal
b.append('<path class="pl3" d="M80,215 L280,215 L320,245 L120,245 Z"/>')  # transverse
b.append(figure(200, 40).replace(f'fill="{SKIN}"', f'fill="{SKIN}" fill-opacity=".55"').replace(f'stroke="{SKIN}"', f'stroke="{SKIN}" stroke-opacity=".55"'))
b += [lbl("Sagittal plane: left and right", 250, 80, anchor="start", sub="Movements: flexion and extension", sdx=10),
      lbl("Frontal (coronal) plane: front and back", 290, 420, anchor="start", sub="Movements: abduction, adduction, lateral flexion", sdx=10),
      lbl("Transverse plane: upper and lower", 320, 245, anchor="start", sub="Movements: rotation (medial and lateral)", sdx=10)]
b.append(cap(20, 495, "Midsagittal (median) = equal halves. Parasagittal = unequal halves. Transverse sections are cross sections.", anchor="start"))
D["kin-planes"] = svg(600, 510, "\n".join(b), "Body planes and the movements in each")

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
  ("Anterior triangle of the neck", 254, 94, 175, 60),
  ("Posterior triangle of the neck", 236, 98, 175, 95),
  ("Axilla", 222, 118, 175, 130),
  ("Antecubital fossa (inner elbow)", 202, 182, 175, 175),
  ("Xiphoid process", 260, 150, 175, 215),
  ("Femoral triangle", 242, 240, 175, 255),
]
sites_back = [
  ("Occipital nerves (below the skull)", 550, 76, 625, 60),
  ("Kidney area (below the 12th rib)", 562, 196, 625, 195),
  ("Cubital tunnel (ulnar nerve, elbow)", 488, 182, 625, 160),
  ("Popliteal fossa (back of the knee)", 566, 330, 625, 330),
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

# 7. Body mechanics
b = []
# table side view for bow stance
b.append('<rect x="200" y="200" width="230" height="16" rx="4" fill="#bfa58a"/><line x1="215" y1="216" x2="215" y2="320" stroke="#a08870" stroke-width="6"/><line x1="415" y1="216" x2="415" y2="320" stroke="#a08870" stroke-width="6"/>')
b.append('<ellipse cx="320" cy="190" rx="100" ry="12" fill="#e7d3bf"/>')
# bow stance figure facing right (side view)
b.append(f'<circle cx="150" cy="90" r="17" fill="{SKIN}"/>')
b.append(f'<line x1="140" y1="110" x2="118" y2="205" stroke="{SKIN}" stroke-width="22" stroke-linecap="round"/>')  # trunk leaning forward
b.append(f'<polyline points="118,205 160,255 175,320" fill="none" stroke="{SKIN}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>')  # front leg
b.append(f'<polyline points="118,205 80,260 45,320" fill="none" stroke="{SKIN}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>')  # back leg straight
b.append(f'<polyline points="140,118 175,160 222,186" fill="none" stroke="{SKIN}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>')  # arm to table
b.append(arrow(240, 175, 330, 175))
b += [lbl("Bow (lunge) stance: long strokes along the table", 20, 30, anchor="start", size=14),
      lbl("Back foot stays on the floor; push from the legs", 45, 320, 45, 320, anchor="start"),
      lbl("Back straight; lean in from the core", 185, 80, 132, 150, anchor="start"),
      lbl("Wrists neutral, joints stacked", 222, 186, 222, 186, anchor="start")]
# horse stance front view at right
ox = 600
b.append(f'<circle cx="{ox}" cy="95" r="17" fill="{SKIN}"/><rect x="{ox-22}" y="115" width="44" height="80" rx="12" fill="{SKIN}"/>')
b.append(f'<polyline points="{ox-14},190 {ox-45},250 {ox-50},320" fill="none" stroke="{SKIN}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>')
b.append(f'<polyline points="{ox+14},190 {ox+45},250 {ox+50},320" fill="none" stroke="{SKIN}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>')
b.append(f'<polyline points="{ox-22},125 {ox-36},165 {ox-24},208" fill="none" stroke="{SKIN}" stroke-width="12" stroke-linecap="round"/><polyline points="{ox+22},125 {ox+36},165 {ox+24},208" fill="none" stroke="{SKIN}" stroke-width="12" stroke-linecap="round"/>')
b.append(f'<rect x="{ox-80}" y="212" width="160" height="16" rx="4" fill="#bfa58a" fill-opacity=".92"/><line x1="{ox-68}" y1="228" x2="{ox-68}" y2="320" stroke="#a08870" stroke-width="6"/><line x1="{ox+68}" y1="228" x2="{ox+68}" y2="320" stroke="#a08870" stroke-width="6"/>')
b += [lbl("Horse stance: work directly in front", 500, 30, anchor="start", size=14),
      lbl("Feet wide, knees soft", ox + 62, 300, ox + 50, 316, anchor="start")]
b.append(cap(20, 365, "Table height: AMTA suggests starting at about half your own height, then adjusting for leg and torso length.", anchor="start", size=13))
D["prac-body-mechanics"] = svg(840, 380, "\n".join(b), "Body mechanics: bow and horse stances")

for k, v in D.items():
    (OUT / f"{k}.svg").write_text(v, encoding="utf-8")
print("wrote", len(D))
