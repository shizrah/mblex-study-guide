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
b = []
S = SKIN
b.append(f'<ellipse cx="200" cy="60" rx="24" ry="28" fill="{S}"/>')
b.append(f'<path d="M188,84 L206,84 L210,104 L184,104 Z" fill="{S}"/>')
b.append(f'<path d="M180,100 Q214,96 222,120 Q228,170 214,206 Q206,232 214,256 L178,262 Q172,232 178,206 Q170,160 180,100 Z" fill="{S}"/>')
b.append(f'<polyline points="196,116 198,190 204,252" fill="none" stroke="#dcc6b2" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>')
b.append(f'<polyline points="196,250 200,350 194,438" fill="none" stroke="{S}" stroke-width="34" stroke-linecap="round" stroke-linejoin="round"/>')
b.append(f'<path d="M180,440 L232,440 Q240,452 230,456 L180,456 Z" fill="{S}"/>')
b.append('<line x1="194" y1="20" x2="194" y2="470" stroke="#2b59c3" stroke-width="2" stroke-dasharray="7 5"/>')
b.append('<path d="M188,470 L200,470 L194,482 Z" fill="#2b59c3"/>')
for name, y in [("Earlobe", 62), ("Shoulder joint", 118), ("Greater trochanter", 252), ("Slightly in front of the knee joint", 350), ("Slightly in front of the lateral malleolus", 436)]:
    b.append(f'<circle cx="194" cy="{y}" r="4" fill="#2b59c3"/>')
    b.append(lbl(name, 330, y, 196, y, anchor="start"))
b.append(cap(20, 500, "Side view of ideal standing posture: the plumb line falls through these landmarks.", anchor="start"))
D["asmt-plumb"] = svg(640, 515, "\n".join(b), "Plumb line landmarks, side view")

# Spinal curves
def spine(cx, pts, n=17, w=16):
    import math
    out = []
    # pts: list of (x,y) control points of a smooth path; sample with Catmull-Rom
    def cr(p0, p1, p2, p3, t):
        return tuple(0.5 * ((2 * p1[i]) + (-p0[i] + p2[i]) * t + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * t * t + (-p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]) * t ** 3) for i in range(2))
    P = [pts[0]] + pts + [pts[-1]]
    samples = []
    for i in range(1, len(P) - 2):
        for k in range(12):
            samples.append(cr(P[i - 1], P[i], P[i + 1], P[i + 2], k / 12))
    samples.append(pts[-1])
    acc = [0.0]
    for a_, b_ in zip(samples, samples[1:]):
        acc.append(acc[-1] + math.hypot(b_[0] - a_[0], b_[1] - a_[1]))
    for j in range(n):
        target = acc[-1] * j / (n - 1)
        k = min(range(len(acc)), key=lambda i: abs(acc[i] - target))
        x, y = samples[k]
        out.append(f'<rect x="{cx + x - w / 2:.1f}" y="{y - 6:.1f}" width="{w}" height="12" rx="4" fill="#e9dcc6" stroke="#bda98c"/>')
    return "".join(out)
b = []
cols = [("Normal curves", "gentle S-shape",
         [(4, 45), (14, 75), (4, 105), (-14, 150), (-6, 200), (14, 245), (2, 290)]),
        ("Hyperkyphosis", "rounded upper back",
         [(10, 45), (20, 75), (2, 105), (-34, 155), (-12, 210), (12, 250), (2, 290)]),
        ("Hyperlordosis", "swayback low back",
         [(4, 45), (14, 75), (4, 105), (-12, 150), (6, 195), (34, 240), (4, 290)]),
        ("Scoliosis", "sideways curve",
         [(0, 45), (4, 80), (26, 130), (16, 180), (-20, 230), (-6, 265), (0, 290)])]
for i, (t, sub, pts) in enumerate(cols):
    cx = 100 + i * 190
    b.append(f'<rect x="{cx-85}" y="15" width="170" height="300" rx="12" fill="#f7f5f2" stroke="#e3ddd5"/>')
    b.append(spine(cx, pts))
    b.append(cap(cx - 75, 32, "back view" if i == 3 else "side view, facing right", 10, anchor="start"))
    b.append(lbl(t, cx, 336, anchor="middle", size=14, sub=sub, sdy=18).replace('y="360"', 'y="358"'))
D["asmt-spine-curves"] = svg(780, 390, "\n".join(b), "Spinal curves: normal, hyperkyphosis, hyperlordosis, scoliosis")

# Gait cycle
b = []
b.append('<rect x="30" y="80" width="420" height="40" rx="6" class="acf" fill-opacity=".85"/>')
b.append('<rect x="450" y="80" width="280" height="40" rx="6" fill="#c9b29d"/>')
b.append(lbl("Stance phase (about 60%): foot on the ground", 30, 50, anchor="start", size=14))
b.append(lbl("Swing phase (about 40%): foot moving forward", 450, 50, anchor="start", size=14))
for name, x, y in [("Heel strike", 30, 160), ("Foot flat", 150, 200), ("Midstance", 270, 160), ("Toe-off", 450, 200), ("Mid-swing", 590, 160)]:
    b.append(f'<line x1="{x}" y1="120" x2="{x}" y2="{y-8}" stroke="#555"/>')
    b.append(lbl(name, x, y, anchor="middle", size=13))
b.append(cap(30, 250, "Observe from the front, back and side. Antalgic gait (a limp) shortens stance on the painful side.", anchor="start"))
b.append(cap(30, 270, "Trendelenburg gait: the pelvis drops on the swing side, usually from weak hip abductors (gluteus medius).", anchor="start"))
D["asmt-gait"] = svg(800, 285, "\n".join(b), "The gait cycle", dx=25)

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
