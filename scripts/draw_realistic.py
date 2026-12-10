#!/usr/bin/env python3
"""Hand-tuned realistic diagrams (second realism pass, December 2026).

Writes the diagrams listed in BUILD to data/diagrams/. These carry
"style": "realistic" in data/diagrams.json, so make_diagrams.py and the
illustrator agent leave them alone. All artwork is original (MIT).

Usage:
    python3 scripts/draw_realistic.py            # all
    python3 scripts/draw_realistic.py ben-strokes kin-movements
"""
import sys
import math as m
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from art_kit import *  # noqa: F401,F403

OUT = Path(__file__).resolve().parent.parent / "data" / "diagrams"
RM = "@media (prefers-reduced-motion:no-preference){%s}"
REGS = []  # hit areas for the app's "Find it" mode, inserted before the first label


def reg(label, d):
    REGS.append(f'<path class="reg" data-for="{label}" d="{d}" fill="#000" fill-opacity="0"/>')


def rect_d(x, y, w, h):
    return f"M{x:.0f},{y:.0f} h{w:.0f} v{h:.0f} h{-w:.0f} Z"


def ell_d(cx, cy, rx, ry):
    return f"M{cx-rx:.1f},{cy:.1f} a{rx:.1f},{ry:.1f} 0 1,0 {2*rx:.1f},0 a{rx:.1f},{ry:.1f} 0 1,0 {-2*rx:.1f},0 Z"


def arrowhead(x, y, ang, size=9, color="#d9772b"):
    a = m.radians(ang)
    p1 = (x - size * m.cos(a) + size * .55 * m.sin(a), y - size * m.sin(a) - size * .55 * m.cos(a))
    p2 = (x - size * m.cos(a) - size * .55 * m.sin(a), y - size * m.sin(a) + size * .55 * m.cos(a))
    return f'<path d="M{x:.1f},{y:.1f} L{p1[0]:.1f},{p1[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f} Z" fill="{color}"/>'


def path_arrow(pts, color="#d9772b", w=3.5, dash=None, cls=""):
    d = smooth(pts, False)
    a, b = pts[-2], pts[-1]
    ang = m.degrees(m.atan2(b[1] - a[1], b[0] - a[0]))
    da = f' stroke-dasharray="{dash}"' if dash else ""
    c = f' class="{cls}"' if cls else ""
    return (f'<g{c}><path d="{d}" fill="none" stroke="#fff" stroke-width="{w+3}" stroke-linecap="round" opacity=".7"{da}/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{da}/>{arrowhead(b[0], b[1], ang, 11, color)}</g>')


def panel_frame(D, x, y, w, h):
    cp = D.clip(f"M{x},{y} h{w} v{h} h{-w} Z")
    return cp, f'<rect x="{x-1}" y="{y-1}" width="{w+2}" height="{h+2}" rx="10" fill="#f3ede5" stroke="#dcd2c4"/>'


SCRUB = ("#1f4f4b", "#2f6f6a", "#3f8a83", "#5aa59d")


# ---------------------------------------------------------------- ben-strokes
def ben_strokes():
    D = Defs("bs")
    W, H = 960, 690
    PW, PH = 296, 220
    cols = [24, 332, 640]
    body = []
    css = []

    def scene(px, py, ox, oy, s):
        cp, fr = panel_frame(D, px, py, PW, PH)
        back, lm = prone_back(D, ox, oy, s)
        return cp, fr, back, lm

    def caption(x, y, name, desc):
        reg(name, rect_d(x, y, PW, PH))
        lines = desc
        t = lbl(name, x + 14, y + PH + 26, size=17)
        sub = "".join(f'<text x="{x+14}" y="{y+PH+50+i*17}" font-size="13" fill="#444">{ln}</text>' for i, ln in enumerate(lines))
        return t + sub

    # 1 Effleurage: two flat hands glide up the back toward the heart, ghosts trail behind
    px, py = cols[0], 20
    cp, fr, back, lm = scene(px, py, px + 60, py + 110, .78)
    art = [back]
    for k, op in ((70, .22), (35, .45), (0, 1)):
        g = f'<g opacity="{op}" class="{"ef-h" if k == 0 else ""}">'
        for sg, fl in ((-1, True), (1, False)):
            wx, wy = px + 200 + k, py + 110 + sg * 22
            if k == 0:
                g += forearm(D, (wx + 70, wy + sg * 60 + 40), (wx + 8, wy + sg * 4), s=.85, sleeve=SCRUB)
            g += hand(D, (wx, wy), ang=-90 + sg * 6, s=.85, view="dorsal", flip=fl)
        g += "</g>"
        art.append(g)
    art.append(path_arrow([(px + 280, py + 50), (px + 210, py + 44), (px + 120, py + 50)]))
    art.append(path_arrow([(px + 280, py + 170), (px + 210, py + 176), (px + 120, py + 170)]))
    body.append(fr + f'<g clip-path="{cp}">{"".join(art)}</g>')
    body.append(caption(px, py, "Effleurage", ["Gliding strokes; introduces touch,", "spreads lubricant, links areas."]))
    css.append(".ef-h{animation:efh 2.6s ease-in-out infinite}@keyframes efh{0%{transform:translateX(30px);opacity:0}25%{opacity:1}80%{opacity:1}100%{transform:translateX(-40px);opacity:0}}")

    # 2 Petrissage: hands knead the upper trapezius, lifting a roll of tissue between them
    px, py = cols[1], 20
    cp, fr, back, lm = scene(px, py, px + 110, py + 120, 1.0)
    art = [back]
    tx, ty = lm["ltrap"]
    tx, ty = tx + 34, ty + 26
    ridge = [(tx - 40, ty + 4), (tx - 10, ty - 10), (tx + 30, ty - 12), (tx + 58, ty + 2), (tx + 30, ty + 6), (tx - 10, ty + 8)]
    rg = D.lin([(0, SKIN[3], None), (.5, SKIN[2], None), (1, SKIN[0], None)], tx, ty - 12, tx, ty + 8)
    art.append(f'<g class="pe-f"><path d="{smooth(ridge)}" fill="{rg}" stroke="{OUTL}" stroke-width="1"/></g>')
    for wx, wy, a, fl in ((tx - 14, ty + 52, -8, False), (tx + 44, ty + 56, 12, True)):
        art.append(forearm(D, (wx + 20 * (1 if fl else -1) + 10, wy + 90), (wx, wy), s=.9, sleeve=SCRUB))
        art.append(hand(D, (wx, wy), ang=a, s=.92, view="dorsal", curl=32, flip=fl, thumb=(-30, 10)))
    cx_, cy_ = tx + 112, ty + 30
    art.append(path_arrow([(cx_ + 30, cy_ + 6), (cx_ + 18, cy_ + 30), (cx_ - 8, cy_ + 34), (cx_ - 26, cy_ + 16), (cx_ - 22, cy_ - 8)]))
    body.append(fr + f'<g clip-path="{cp}">{"".join(art)}</g>')
    body.append(caption(px, py, "Petrissage", ["Kneading: lift, squeeze and release", "the muscle belly."]))
    css.append(".pe-f{transform-box:fill-box;transform-origin:center bottom;animation:pef 1.8s ease-in-out infinite}@keyframes pef{0%,100%{transform:scaleY(.6)}50%{transform:scaleY(1.2)}}")

    # 3 Friction: two fingertips work across the erector fibres, with a close-up of the fibres
    px, py = cols[2], 20
    cp, fr, back, lm = scene(px, py, px + 10, py + 110, 1.1)
    art = [back]
    ex, ey = lm["lerect"]
    ex -= 30
    wx, wy = ex - 4 + 36.8, ey - 7 + 58.9
    art.append(f'<g class="fr-h">' + forearm(D, (wx + 50, wy + 70), (wx, wy), s=.9, sleeve=SCRUB) + hand(D, (wx, wy), ang=-35, s=.9, view="dorsal", curl=12, spread=.6) + "</g>")
    art.append(path_arrow([(ex - 4, ey - 30), (ex - 4, ey + 16)], w=3))
    art.append(path_arrow([(ex - 4, ey + 16), (ex - 4, ey - 30)], w=3))
    # inset: muscle fibres with a cross-fibre arrow
    ix, iy = px + 196, py + 14
    fib = D.lin([(0, "#b5493f", None), (.5, "#d9705f", None), (1, "#a63f37", None)], ix, iy, ix, iy + 84)
    ins = [f'<circle cx="{ix+46}" cy="{iy+44}" r="44" fill="{fib}" stroke="#fff" stroke-width="4"/>']
    icp = D.clip(f"M{ix+2},{iy+44} a44,44 0 1,0 88,0 a44,44 0 1,0 -88,0")
    ins.append(f'<g clip-path="{icp}">' + "".join(f'<path d="M{ix-10},{iy+6+k*9} C{ix+30},{iy+2+k*9} {ix+60},{iy+10+k*9} {ix+100},{iy+5+k*9}" stroke="#7d2a24" stroke-width="1.2" fill="none" opacity=".7"/>' for k in range(10)) + "</g>")
    ins.append(f'<path d="M{ix+46},{iy+14} L{ix+46},{iy+74}" stroke="#fff" stroke-width="4" stroke-linecap="round"/>{arrowhead(ix+46, iy+12, -90, 10, "#fff")}{arrowhead(ix+46, iy+76, 90, 10, "#fff")}')
    ins.append(f'<text x="{ix+46}" y="{iy+104}" text-anchor="middle" font-size="11" fill="#555">across the fibres</text>')
    art.append("".join(ins))
    body.append(fr + f'<g clip-path="{cp}">{"".join(art)}</g>')
    body.append(caption(px, py, "Friction", ["Moves tissue layers under the skin;", "cross-fiber goes across the fibers."]))
    css.append(".fr-h{animation:frh .5s ease-in-out infinite alternate}@keyframes frh{from{transform:translateY(-7px)}to{transform:translateY(7px)}}")

    # 4 Tapotement: side view, loose hands strike alternately with the ulnar edge (hacking)
    px, py = 178, 360
    cp, fr = panel_frame(D, px, py, PW, PH)
    art = []
    art.append(f'<rect x="{px}" y="{py+176}" width="{PW}" height="14" fill="#a7825f"/><rect x="{px}" y="{py+190}" width="{PW}" height="40" fill="#efe7dc"/>')
    # client in profile, lying face down: back contour from shoulder to hip
    prof = [(px - 20, py + 176), (px - 10, py + 138), (px + 40, py + 128), (px + 120, py + 134), (px + 190, py + 140), (px + 240, py + 126), (px + 320, py + 120), (px + 330, py + 176)]
    pg = D.lin([(0, SKIN[3], None), (.5, SKIN[2], None), (1, SKIN[1], None)], 0, py + 120, 0, py + 176)
    art.append(f'<path d="{smooth(prof)}" fill="{pg}" stroke="{OUTL}" stroke-width="1.2"/>')
    art.append(f'<path d="M{px+226},{py+176} C{px+230},{py+132} {px+262},{py+116} {px+330},{py+112} L{px+330},{py+176} Z" fill="#eef1f5" stroke="#b9c1cb"/>')

    def chop(x, top, tilt, cls):
        fa = forearm(D, (x + 40 * m.sin(m.radians(tilt)) + 30, top - 70), (x, top), s=.9, sleeve=SCRUB)
        bl = hand(D, (x, top), ang=180 + tilt * .4, s=.78, view="dorsal", spread=.4, flip=(cls == "ta-b"))
        return f'<g class="{cls}">{fa}{bl}</g>'
    art.append(chop(px + 112, py + 52, 20, "ta-a"))
    art.append(chop(px + 158, py + 44, 30, "ta-b"))
    for k, xx in enumerate((px + 104, px + 150)):
        art.append(f'<path d="M{xx-14},{py+124} q14,-10 28,0 M{xx-20},{py+116} q20,-14 40,0" stroke="#d9772b" stroke-width="2.2" fill="none" opacity=".8"/>')
    art.append(path_arrow([(px + 60, py + 60), (px + 60, py + 108)], w=3))
    art.append(f'<text x="{px+PW-10}" y="{py+212}" text-anchor="end" font-size="11" fill="#555">side view: hacking with the little-finger edge</text>')
    body.append(fr + f'<g clip-path="{cp}">{"".join(art)}</g>')
    body.append(caption(px, py, "Tapotement", ["Percussion: light, rhythmic striking", "of the tissue."]))
    css.append(".ta-a{animation:taa .5s ease-in-out infinite alternate}.ta-b{animation:taa .5s ease-in-out infinite alternate-reverse}@keyframes taa{from{transform:translateY(-14px)}to{transform:translateY(6px)}}")

    # 5 Vibration: a flat hand trembles on the mid-back, sending ripples through the tissue
    px, py = 486, 360
    cp, fr, back, lm = scene(px, py, px + 20, py + 110, .9)
    art = [back]
    mx, my = lm["mid"]
    for r, op in ((26, .7), (42, .5), (58, .3)):
        art.append(f'<ellipse class="vi-r" cx="{mx:.1f}" cy="{my:.1f}" rx="{r*1.25:.1f}" ry="{r:.1f}" fill="none" stroke="#d9772b" stroke-width="2" opacity="{op}"/>')
    art.append(f'<g class="vi-h">' + hand(D, (mx + 34, my + 20), ang=-75, s=1.0, view="dorsal") + "</g>")
    zz = " ".join(f"{mx+40+k*7:.0f},{my-44+(5 if k%2 else -5):.0f}" for k in range(9))
    art.append(f'<polyline points="{zz}" fill="none" stroke="#d9772b" stroke-width="3" stroke-linejoin="round"/>')
    body.append(fr + f'<g clip-path="{cp}">{"".join(art)}</g>')
    body.append(caption(px, py, "Vibration", ["Rhythmic trembling or shaking", "of the tissue."]))
    css.append(".vi-h{animation:vih .09s linear infinite alternate}@keyframes vih{from{transform:translate(-1.5px,-1px)}to{transform:translate(1.5px,1px)}}"
               ".vi-r{transform-box:fill-box;transform-origin:center;animation:vir 1.4s ease-out infinite}@keyframes vir{from{transform:scale(.6)}to{transform:scale(1.15)}}")

    body.append(f'<text x="{W/2}" y="{H-12}" text-anchor="middle" font-size="12" fill="#555">Client lies face down, draped from the waist. Orange arrows show the direction of each stroke.</text>')
    return svg(W, H, "\n".join(body), "The five Swedish strokes", defs=str(D), css=RM % "".join(css))



# ---------------------------------------------------------------- kin-movements
def _dir_ang(a, b):
    return m.degrees(m.atan2(b[0] - a[0], -(b[1] - a[1])))


def arc_arrow(cx, cy, r, a0, a1, color="#d9772b", w=3.2, ry=None):
    """Arc from angle a0 to a1 (deg, 0 = right, clockwise positive) with a head at a1."""
    ry = ry or r
    n = 14
    pts = [(cx + r * m.cos(m.radians(a0 + (a1 - a0) * k / n)), cy + ry * m.sin(m.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    return path_arrow(pts, color, w)


def side_bust(D, sh, s=1.0, tone=SKIN, shirt=SHIRT, hair="#5a3f2e", long_hair=False):
    """Head and trunk seen from the right side, facing +x, shoulder joint at sh."""
    x, y = sh
    tor = [(x - 26 * s, y - 16 * s), (x + 10 * s, y - 20 * s), (x + 26 * s, y - 4 * s), (x + 30 * s, y + 40 * s), (x + 24 * s, y + 90 * s), (x + 26 * s, y + 130 * s),
           (x - 30 * s, y + 130 * s), (x - 26 * s, y + 80 * s), (x - 34 * s, y + 30 * s)]
    g = D.lin([(0, shirt[0], None), (.4, shirt[2], None), (.65, shirt[3], None), (1, shirt[1], None)], x - 34 * s, 0, x + 30 * s, 0)
    out = [limb(D, [(x - 4 * s, y - 14 * s), (x - 2 * s, y - 36 * s)], [26 * s, 24 * s], tone)]
    out.append(f'<path d="{smooth(tor)}" fill="{g}" stroke="#2f4252" stroke-width="1.1"/>')
    hc = (x + 2 * s, y - 62 * s)
    hg = D.rad([(0, tone[3], None), (.6, tone[2], None), (1, tone[1], None)], hc[0] + 6 * s, hc[1] - 4 * s, 30 * s)
    face = [(hc[0] - 20 * s, hc[1] - 4 * s), (hc[0] - 14 * s, hc[1] - 22 * s), (hc[0] + 4 * s, hc[1] - 27 * s), (hc[0] + 18 * s, hc[1] - 16 * s), (hc[0] + 21 * s, hc[1] - 2 * s),
            (hc[0] + 26 * s, hc[1] + 6 * s), (hc[0] + 21 * s, hc[1] + 10 * s), (hc[0] + 19 * s, hc[1] + 20 * s), (hc[0] + 6 * s, hc[1] + 26 * s), (hc[0] - 10 * s, hc[1] + 20 * s), (hc[0] - 18 * s, hc[1] + 10 * s)]
    out.append(f'<path d="{smooth(face)}" fill="{hg}" stroke="{OUTL}" stroke-width="1.1"/>')
    hair = [(hc[0] - 21 * s, hc[1] + 6 * s), (hc[0] - 20 * s, hc[1] - 14 * s), (hc[0] - 4 * s, hc[1] - 30 * s), (hc[0] + 16 * s, hc[1] - 22 * s), (hc[0] + 18 * s, hc[1] - 12 * s), (hc[0] + 2 * s, hc[1] - 14 * s), (hc[0] - 8 * s, hc[1] - 2 * s)]
    out.append(f'<path d="{smooth(hair)}" fill="{hair}"/>')
    if long_hair:
        out.append(f'<path d="{smooth([(hc[0]-20*s, hc[1]-6*s), (hc[0]-24*s, hc[1]+20*s), (hc[0]-18*s, hc[1]+40*s), (hc[0]-6*s, hc[1]+38*s), (hc[0]-8*s, hc[1]+14*s), (hc[0]-6*s, hc[1]-4*s)])}" fill="{hair}"/>')
    out.append(f'<ellipse cx="{hc[0]-4*s:.1f}" cy="{hc[1]+2*s:.1f}" rx="{4*s:.1f}" ry="{6.5*s:.1f}" fill="{tone[1]}" stroke="{OUTL}" stroke-width=".8"/>')
    out.append(f'<ellipse cx="{hc[0]+12*s:.1f}" cy="{hc[1]-3*s:.1f}" rx="{1.8*s:.1f}" ry="{1.4*s:.1f}" fill="#3b2a20"/>')
    return "".join(out)


def arm_side(D, sh, a_up, a_fore, s=1.0, op=1.0, palm="dorsal", tone=SKIN, sleeve=None):
    """Upper arm and forearm from the shoulder; angles from straight down, + = forward (+x)."""
    el = (sh[0] + 76 * s * m.sin(m.radians(a_up)), sh[1] + 76 * s * m.cos(m.radians(a_up)))
    wr = (el[0] + 66 * s * m.sin(m.radians(a_fore)), el[1] + 66 * s * m.cos(m.radians(a_fore)))
    g = limb(D, [sh, el], [32 * s, 23 * s], tone) + forearm(D, el, wr, s * .92, tone) + hand(D, wr, ang=_dir_ang(el, wr), s=.72 * s, view=palm, curl=12, spread=.5, tone=tone)
    if sleeve:
        mid = (sh[0] + (el[0] - sh[0]) * .5, sh[1] + (el[1] - sh[1]) * .5)
        g = g + limb(D, [sh, mid], [36 * s, 31 * s], sleeve, outline="#234")
    return f'<g opacity="{op}">{g}</g>', el, wr


def kin_movements():
    D = Defs("km")
    W, H = 960, 640
    PW, PH = 222, 232
    xs = [14, 252, 490, 728]
    ys = [14, 324]
    body = []
    names = [("Flexion / extension", "angle closes / opens"), ("Abduction / adduction", "away from / toward the midline"),
             ("Medial / lateral rotation", "turns on its long axis"), ("Circumduction", "limb draws a cone"),
             ("Dorsiflexion / plantar flexion", "toes up / toes down"), ("Inversion / eversion", "sole in / sole out"),
             ("Pronation / supination", "palm down / palm up"), ("Lateral flexion", "bends to the side")]
    arts = []
    # 1 flexion / extension at the elbow (side view)
    def p1(x, y):
        sh = (x + 64, y + 64)
        o = [side_bust(D, sh, .8)]
        g, el, wr = arm_side(D, sh, 4, 4, .82, .3); o.append(g)
        g, el, wr = arm_side(D, sh, 4, 140, .82); o.append(g)
        o.append(arc_arrow(el[0], el[1], 62, 82, -36))
        o.append(f'<text x="{x+210}" y="{y+222}" text-anchor="end" font-size="11" fill="#555">elbow, side view</text>')
        return "".join(o)
    # 2 abduction / adduction at the shoulder (front view)
    def p2(x, y):
        cx, sy = x + 74, y + 92
        o = []
        bs, lm = bust_front(D, cx, sy, .55, arms=False)
        r = lm["rsh"]; l = lm["lsh"]
        # left arm hangs
        el = (l[0] - 4, l[1] + 46); wr = (l[0] - 6, l[1] + 88)
        o.append(limb(D, [l, el], [19, 13]) + forearm(D, el, wr, .52) + hand(D, wr, 180, .45, flip=False, view="palmar"))
        # right arm: ghost at the side, solid abducted
        el = (r[0] + 4, r[1] + 46); wr = (r[0] + 6, r[1] + 88)
        o.append('<g opacity=".3">' + limb(D, [r, el], [19, 13]) + forearm(D, el, wr, .52) + hand(D, wr, 180, .45, flip=True, view="palmar") + "</g>")
        a = 98
        el = (r[0] + 46 * m.sin(m.radians(a)), r[1] + 46 * m.cos(m.radians(a))); wr = (el[0] + 42 * m.sin(m.radians(a)), el[1] + 42 * m.cos(m.radians(a)))
        o.append(bs)
        o.append(limb(D, [r, el], [19, 13]) + forearm(D, el, wr, .52) + hand(D, wr, _dir_ang(el, wr), .45, flip=True, view="palmar"))
        o.append(arc_arrow(r[0], r[1], 74, 82, 6))
        return "".join(o)
    # 3 medial / lateral rotation at the hip (front view of the legs)
    def p3(x, y):
        o = []
        cx = x + 111; top = y + 22
        hg = D.lin([(0, "#55606b", None), (.5, "#7b8793", None), (1, "#4c5660", None)], cx - 56, 0, cx + 56, 0)
        for sg in (-1, 1):
            hp = (cx + sg * 24, top + 28); kn = (cx + sg * 27, top + 92); an = (cx + sg * 28, top + 150)
            o.append(limb(D, [hp, (hp[0] + sg * 2, hp[1] + 34), kn, (kn[0], kn[1] + 26), an], [44, 38, 27, 29, 17]))
            o.append(f'<ellipse cx="{kn[0]:.1f}" cy="{kn[1]:.1f}" rx="9" ry="10" fill="{SKIN[3]}" opacity=".6"/>')
            if sg > 0:
                for rot, op in ((-34, .45), (34, .45)):
                    o.append(f'<g opacity="{op}">' + foot_front(D, an, rot, .95) + "</g>")
            o.append(foot_front(D, an, 0, .95))
        o.append(f'<path d="{smooth([(cx-50, top+12), (cx-48, top-2), (cx+48, top-2), (cx+50, top+12), (cx+50, top+44), (cx+4, top+48), (cx, top+34), (cx-4, top+48), (cx-50, top+44)])}" fill="{hg}" stroke="#3f4850"/>')
        rx = cx + 28
        o.append(arc_arrow(rx, top + 108, 26, 200, 340, ry=8))
        o.append(f'<text x="{rx-58}" y="{top+204}" font-size="11" fill="#555">toes in</text><text x="{rx+16}" y="{top+204}" font-size="11" fill="#555">toes out</text>')
        return "".join(o)
    # 4 circumduction at the shoulder (side view, arm traces a cone)
    def p4(x, y):
        sh = (x + 70, y + 70)
        o = [side_bust(D, sh, .8)]
        for a, op in ((30, .22), (75, .22), (120, .22)):
            g, el, wr = arm_side(D, sh, a, a, .82, op); o.append(g)
        g, el, wr = arm_side(D, sh, 52, 52, .82); o.append(g)
        cxe, cye = sh[0] + 112, sh[1] + 52
        o.append(f'<path d="M{sh[0]},{sh[1]} L{cxe-12},{cye-46} M{sh[0]},{sh[1]} L{cxe+10},{cye+46}" stroke="#d9772b" stroke-width="1.2" stroke-dasharray="4 4" opacity=".7"/>')
        o.append(arc_arrow(cxe, cye, 24, -80, 250, ry=48))
        return "".join(o)
    # 5 dorsiflexion / plantar flexion at the ankle (side view)
    def p5(x, y):
        kn = (x + 90, y + 20); an = (x + 96, y + 140)
        o = [limb(D, [kn, (kn[0] + 2, kn[1] + 40), an], [40, 38, 20])]
        o.append('<g opacity=".3">' + foot_side(D, an, -38, 1.0) + "</g>")
        o.append(foot_side(D, an, 16, 1.0))
        o.append(arc_arrow(an[0], an[1] + 6, 92, -2, -26))
        o.append(arc_arrow(an[0], an[1] + 6, 92, 12, 46))
        o.append(f'<text x="{x+168}" y="{y+110}" font-size="11" fill="#555">up</text><text x="{x+150}" y="{y+218}" font-size="11" fill="#555">down</text>')
        return "".join(o)
    # 6 inversion / eversion at the ankle (back view of the right foot)
    def p6(x, y):
        kn = (x + 111, y + 20); an = (x + 111, y + 140)
        o = [limb(D, [kn, (kn[0], kn[1] + 40), an], [46, 42, 22])]
        o.append('<g opacity=".3">' + foot_back(D, an, -16, 1.15) + "</g>")
        o.append(foot_back(D, an, 22, 1.15))
        o.append(arc_arrow(an[0], an[1] + 16, 60, 150, 112))
        o.append(arc_arrow(an[0], an[1] + 16, 60, 30, 68))
        o.append(f'<text x="{x+22}" y="{y+150}" font-size="11" fill="#555">sole in</text><text x="{x+162}" y="{y+150}" font-size="11" fill="#555">sole out</text>')
        o.append(f'<text x="{x+60}" y="{y+218}" font-size="11" fill="#555">right foot, back view</text>')
        return "".join(o)
    # 7 pronation / supination of the forearm
    def p7(x, y):
        o = []
        for k, (vw, txt) in enumerate((("palmar", "palm up: supination"), ("dorsal", "palm down: pronation"))):
            yy = y + 60 + k * 90
            el = (x + 18, yy); wr = (x + 120, yy)
            o.append(forearm(D, el, wr, .95) + hand(D, wr, 90, .9, view=vw, flip=(k == 0), curl=8, spread=.5))
            o.append(f'<text x="{x+20}" y="{yy+34}" font-size="11" fill="#555">{txt}</text>')
        o.append(arc_arrow(x + 186, y + 105, 14, -90, 200, ry=40))
        return "".join(o)
    # 8 lateral flexion of the trunk (front view)
    def p8(x, y):
        cx, sy = x + 111, y + 86
        g0, _ = bust_front(D, cx, sy, .6, bend=0)
        g1, lm = bust_front(D, cx, sy, .6, bend=15)
        o = [f'<g opacity=".25">{g0}</g>', g1]
        o.append(arc_arrow(cx, sy + 64, 130, -96, -66))
        return "".join(o)
    for i, f in enumerate((p1, p2, p3, p4, p5, p6, p7, p8)):
        x, y = xs[i % 4], ys[i // 4]
        cp, fr = panel_frame(D, x, y, PW, PH)
        body.append(fr + f'<g clip-path="{cp}">{f(x, y)}</g>')
        n, sub = names[i]
        reg(n, rect_d(x, y, PW, PH))
        body.append(lbl(n, x + PW / 2, y + PH + 4, anchor="middle", size=14, sub=sub))
    return svg(W, H, "\n".join(body), "Movement terms at synovial joints", defs=str(D))


# ---------------------------------------------------------------- kin-planes-motion (animated)
def legs_front(D, cx, top, s=1.0):
    o = []
    hg = D.lin([(0, "#55606b", None), (.5, "#7b8793", None), (1, "#4c5660", None)], cx - 50 * s, 0, cx + 50 * s, 0)
    for sg in (-1, 1):
        hp = (cx + sg * 22 * s, top + 26 * s); kn = (cx + sg * 25 * s, top + 92 * s); an = (cx + sg * 26 * s, top + 158 * s)
        o.append(limb(D, [hp, (hp[0] + sg * 2 * s, hp[1] + 34 * s), kn, (kn[0], kn[1] + 26 * s), an], [42 * s, 36 * s, 25 * s, 27 * s, 15 * s]))
        o.append(foot_front(D, an, sg * 8, .8 * s))
    o.append(f'<path d="{smooth([(cx-50*s, top+10*s), (cx-48*s, top-4*s), (cx+48*s, top-4*s), (cx+50*s, top+10*s), (cx+50*s, top+44*s), (cx+4*s, top+48*s), (cx, top+34*s), (cx-4*s, top+48*s), (cx-50*s, top+44*s)])}" fill="{hg}" stroke="#3f4850"/>')
    return "".join(o)


def legs_side(D, hip, s=1.0, tone=SKIN, pants=None):
    kn = (hip[0] + 4 * s, hip[1] + 70 * s); an = (hip[0], hip[1] + 140 * s)
    if pants:
        o = [limb(D, [hip, (hip[0] + 3 * s, hip[1] + 36 * s), kn, (kn[0] - 2 * s, kn[1] + 30 * s), an], [48 * s, 42 * s, 30 * s, 31 * s, 22 * s], pants, outline="#223")]
        o.append(foot_side(D, an, 0, .72 * s, ("#1d1f22", "#2c2f33", "#3d4146", "#5a5f66")))
        return "".join(o)
    o = [limb(D, [hip, (hip[0] + 3 * s, hip[1] + 36 * s), kn, (kn[0] - 2 * s, kn[1] + 30 * s), an], [46 * s, 40 * s, 26 * s, 30 * s, 15 * s], tone)]
    o.append(foot_side(D, an, 0, .7 * s, tone))
    hg = D.lin([(0, "#4c5660", None), (.5, "#7b8793", None), (1, "#55606b", None)], hip[0] - 30 * s, 0, hip[0] + 30 * s, 0)
    o.append(f'<path d="{smooth([(hip[0]-30*s, hip[1]-26*s), (hip[0]+28*s, hip[1]-26*s), (hip[0]+30*s, hip[1]+20*s), (hip[0]+26*s, hip[1]+44*s), (hip[0]-24*s, hip[1]+44*s), (hip[0]-32*s, hip[1]+10*s)])}" fill="{hg}" stroke="#3f4850"/>')
    return "".join(o)


def kin_planes_motion():
    D = Defs("pm")
    W, H = 960, 470
    body = []
    PL = [("#2b59c3", .13), ("#0f7d73", .12), ("#d9772b", .16)]
    xs = [20, 335, 650]
    PW, PH = 290, 350
    for i, x in enumerate(xs):
        c, a = PL[i]
        cls = f' class="s{i+1}"' if i else ""
        # the plane: a tinted pane seen face-on, with a thin perspective edge
        body.append(f'<g{cls}><path d="M{x},{20} h{PW} v{PH} h{-PW} Z" fill="{c}" fill-opacity="{a}" stroke="{c}" stroke-width="1.6" rx="12"/>'
                    f'<path d="M{x+PW},{20} l14,-10 v{PH} l-14,10" fill="{c}" fill-opacity="{a*1.6}" stroke="{c}" stroke-width="1"/></g>')
    # 1 sagittal: side view, arm flexes forward
    x = xs[0]; sh = (x + 128, 128)
    f1 = [legs_side(D, (sh[0] - 2, sh[1] + 100), .82), side_bust(D, sh, .78)]
    g, el, wr = arm_side(D, sh, 0, 0, .8)
    f1.append(f'<g opacity=".25">{g}</g>')
    f1.append(f'<g class="pm-a1">{g}</g>')
    f1.append(f'<text x="{x+PW/2}" y="44" text-anchor="middle" font-size="12" fill="#444">Side view, facing right</text>')
    f1.append(arc_arrow(sh[0], sh[1], 124, 84, -64))
    body.append("".join(f1))
    # 2 frontal: front view, arm abducts
    x = xs[1]; cx, sy = x + PW / 2, 128
    bs, lm = bust_front(D, cx, sy, .56, arms=False)
    r, l = lm["rsh"], lm["lsh"]
    def arm_front(shp, sg, a):
        el = (shp[0] + 47 * m.sin(m.radians(a)) * sg, shp[1] + 47 * m.cos(m.radians(a)))
        wr = (el[0] + 43 * m.sin(m.radians(a)) * sg, el[1] + 43 * m.cos(m.radians(a)))
        return limb(D, [shp, el], [19, 14]) + forearm(D, el, wr, .53) + hand(D, wr, _dir_ang(el, wr), .46, flip=(sg > 0), view="palmar")
    f2 = [legs_front(D, cx, sy + 68, .78), bs, arm_front(l, -1, 6)]
    f2.append(f'<g opacity=".25">{arm_front(r, 1, 6)}</g><g class="pm-a2">{arm_front(r, 1, 6)}</g>')
    f2.append(f'<text x="{x+PW/2}" y="44" text-anchor="middle" font-size="12" fill="#444">Front view</text>')
    f2.append(arc_arrow(r[0], r[1], 104, 84, -70))
    body.append(f'<g class="s2">{"".join(f2)}</g>')
    # 3 transverse: top view of head and shoulders, turning
    x = xs[2]; c = (x + PW / 2, 190)
    sg_ = D.lin([(0, SHIRT[0], None), (.5, SHIRT[3], None), (1, SHIRT[0], None)], c[0], c[1] - 40, c[0], c[1] + 40)
    hg = D.rad([(0, "#7a5a44", None), (.7, "#5a3f2e", None), (1, "#3f2c20", None)], c[0] - 4, c[1] - 6, 40)
    top = [f'<path d="{smooth([(c[0]-104, c[1]-6), (c[0]-90, c[1]-30), (c[0]-40, c[1]-38), (c[0], c[1]-34), (c[0]+40, c[1]-38), (c[0]+90, c[1]-30), (c[0]+104, c[1]-6), (c[0]+92, c[1]+24), (c[0]+40, c[1]+34), (c[0], c[1]+30), (c[0]-40, c[1]+34), (c[0]-92, c[1]+24)])}" fill="{sg_}" stroke="#2f4252"/>']
    for sg in (-1, 1):
        top.append(f'<ellipse cx="{c[0]+sg*98:.1f}" cy="{c[1]:.1f}" rx="16" ry="24" fill="{SKIN[2]}" stroke="{OUTL}"/>')
    top.append(f'<path d="M{c[0]-6},{c[1]-44} l6,-16 l6,16 Z" fill="{SKIN[2]}" stroke="{OUTL}"/>')
    top.append(f'<ellipse cx="{c[0]}" cy="{c[1]-8}" rx="30" ry="34" fill="{hg}" stroke="#3a281c"/>')
    for sg in (-1, 1):
        top.append(f'<ellipse cx="{c[0]+sg*30}" cy="{c[1]-10}" rx="4" ry="7" fill="{SKIN[1]}" stroke="{OUTL}" stroke-width=".8"/>')
    for k in range(-3, 4):
        top.append(f'<path d="M{c[0]+k*7},{c[1]-38} q{k*2},30 {k*4},58" stroke="#2f2117" stroke-width=".8" opacity=".35" fill="none"/>')
    f3 = [f'<g opacity=".25">{"".join(top)}</g>', f'<g class="pm-a3">{"".join(top)}</g>']
    f3.append(f'<path d="M{c[0]},{c[1]-60} L{c[0]},{c[1]-120}" stroke="#555" stroke-width="1.2" stroke-dasharray="4 4"/>')
    f3.append(f'<text x="{c[0]}" y="{c[1]-126}" text-anchor="middle" font-size="11" fill="#555">nose points forward (anterior)</text>')
    f3.append(arc_arrow(c[0], c[1] - 8, 70, 200, 340, ry=70))
    f3.append(f'<text x="{x+PW/2}" y="44" text-anchor="middle" font-size="12" fill="#444">Top view (looking down)</text>')
    body.append(f'<g class="s3">{"".join(f3)}</g>')
    subs = [("Sagittal plane", "flexion and extension"), ("Frontal (coronal) plane", "abduction and adduction"), ("Transverse plane", "rotation")]
    for i, (n, sb) in enumerate(subs):
        reg(n, rect_d(xs[i], 20, PW, PH))
        cls = f' class="s{i+1}"' if i else ""
        body.append(f'<g{cls}>{lbl(n, xs[i] + PW/2, 382, anchor="middle", size=15, sub=sb)}</g>')
    body.append(f'<text x="{W/2}" y="{H-12}" text-anchor="middle" font-size="12" fill="#555">In each view the page is the plane: the limb moves flat along it, turning about an axis that points out of the page.</text>')
    css = RM % (f".an-pm .pm-a1{{transform-origin:{sh[0]}px {sh[1]}px;animation:pm1 4s ease-in-out infinite}}@keyframes pm1{{40%{{transform:rotate(-150deg)}}70%{{transform:rotate(25deg)}}}}"
                f".an-pm .pm-a2{{transform-origin:{r[0]:.0f}px {r[1]:.0f}px;animation:pm2 4s ease-in-out infinite}}@keyframes pm2{{45%{{transform:rotate(-150deg)}}}}"
                f".an-pm .pm-a3{{transform-origin:{c[0]:.0f}px {c[1]-8:.0f}px;animation:pm3 4s ease-in-out infinite}}@keyframes pm3{{25%{{transform:rotate(35deg)}}75%{{transform:rotate(-35deg)}}}}")
    return svg(W, H, "\n".join(body), "Movements in the three body planes", defs=str(D), css=css, steps=3, cls="an-pm")


# ---------------------------------------------------------------- ethics scenes
SHEET = ("#b9c1cb", "#dfe4ea", "#f3f5f8", "#ffffff")
PANTS = ("#1f4f4b", "#2a625e", "#357a74", "#4a948d")


def room(D, W, H, floor_y, x=0, y=0):
    wall = D.lin([(0, "#f4ede4", None), (1, "#e8ddcf", None)], 0, y, 0, floor_y)
    flr = D.lin([(0, "#c8ab8a", None), (1, "#a88a6a", None)], 0, floor_y, 0, H)
    return (f'<rect x="{x}" y="{y}" width="{W}" height="{floor_y-y}" fill="{wall}"/><rect x="{x}" y="{floor_y-6}" width="{W}" height="6" fill="#d6c7b4"/>'
            f'<rect x="{x}" y="{floor_y}" width="{W}" height="{H-floor_y}" fill="{flr}"/>'
            f'<path d="M{x},{floor_y+(H-floor_y)/3:.0f} h{W} M{x},{floor_y+2*(H-floor_y)/3:.0f} h{W}" stroke="#9a7c5d" opacity=".45"/>')


def table_side(D, x, y, w, floor_y):
    wd = D.lin([(0, "#a7825f", None), (1, "#7a5b40", None)], 0, y, 0, y + 16)
    pad = D.lin([(0, "#e7e1d8", None), (1, "#c9c0b3", None)], 0, y - 14, 0, y)
    return (f'<rect x="{x}" y="{y-14}" width="{w}" height="16" rx="7" fill="{pad}" stroke="#b5aa9b"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="12" rx="4" fill="{wd}"/>'
            f'<path d="M{x+24},{y+12} L{x+14},{floor_y} M{x+w-24},{y+12} L{x+w-14},{floor_y} M{x+40},{y+12} L{x+50},{floor_y} M{x+w-40},{y+12} L{x+w-50},{floor_y}" stroke="#7a5b40" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M{x+20},{y+60} H{x+w-20}" stroke="#7a5b40" stroke-width="4"/>')


def standing_therapist(D, sh, s=1.0, arm=(8, 30)):
    o = [legs_side(D, (sh[0] - 2, sh[1] + 100 * s), 1.02 * s, SKIN2, PANTS)]
    o.append(side_bust(D, sh, s, tone=SKIN2, shirt=PANTS, hair="#211a16"))
    g, el, wr = arm_side(D, sh, arm[0], arm[1], .95 * s, tone=SKIN2, sleeve=PANTS)
    o.append(g)
    return "".join(o), wr


def seated_client(D, hip, s=1.0, facing=1):
    """Client sitting on the table edge, wrapped in a sheet; facing +1 = right, -1 = left."""
    hx, hy = hip
    sh = (hx + 4 * s, hy - 112 * s)
    kn = (hx + 78 * s, hy + 2 * s); an = (hx + 80 * s, hy + 82 * s)
    o = [limb(D, [kn, (kn[0] + 1 * s, kn[1] + 40 * s), an], [30 * s, 28 * s, 15 * s]), foot_side(D, an, 0, .7 * s)]
    o.append(limb(D, [(hx - 8 * s, hy - 10 * s), kn], [50 * s, 32 * s], SHEET, outline="#aab3be"))
    o.append(side_bust(D, sh, s * .95, shirt=SHEET, hair="#7b4b2a", long_hair=True))
    g, el, wr = arm_side(D, sh, 24, 64, .9 * s)
    o.append(g)
    for k in range(3):
        o.append(f'<path d="M{hx-20*s+k*14*s:.1f},{hy-60*s:.1f} q{6*s:.1f},{30*s:.1f} {2*s:.1f},{56*s:.1f}" stroke="#c6cdd6" stroke-width="1.2" fill="none"/>')
    body = "".join(o)
    if facing < 0:
        body = f'<g transform="translate({2*hx:.1f},0) scale(-1,1)">{body}</g>'
    return body


def bubble(x, y, w, h, tail, fill="#fff", stroke="#c9c2b8"):
    tx, ty = tail
    return (f'<path d="M{x+12},{y} H{x+w-12} Q{x+w},{y} {x+w},{y+12} V{y+h-12} Q{x+w},{y+h} {x+w-12},{y+h} H{x+w*.55} L{tx},{ty} L{x+w*.38},{y+h} H{x+12} Q{x},{y+h} {x},{y+h-12} V{y+12} Q{x},{y} {x+12},{y} Z" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')


def eth_transference():
    D = Defs("tr")
    W, H, FL = 960, 520, 380
    o = [room(D, W, 420, FL)]
    o.append(f'<rect x="700" y="50" width="130" height="110" rx="4" fill="#dfeaf1" stroke="#bfae98" stroke-width="5"/><path d="M765,50 V160 M700,105 H830" stroke="#bfae98" stroke-width="4"/>')
    o.append(table_side(D, 520, 262, 300, FL))
    o.append(seated_client(D, (720, 250), 1.0, facing=-1))
    th, wr = standing_therapist(D, (300, 152), 1.0, arm=(10, 26))
    o.append(th)
    # transference: client -> therapist (blue, upper arc); countertransference: therapist -> client (orange, lower arc)
    o.append(path_arrow([(690, 100), (600, 60), (470, 56), (360, 72)], color="#2b59c3", w=4))
    o.append(path_arrow([(360, 200), (470, 226), (580, 220), (660, 186)], color="#d9772b", w=4))
    o.append(bubble(548, 120, 128, 40, (650, 176)) + '<text x="612" y="145" text-anchor="middle" font-size="12" fill="#444">"You\'re like my mom."</text>')
    o.append(bubble(140, 40, 118, 40, (250, 92)) + '<text x="199" y="65" text-anchor="middle" font-size="12" fill="#444">"I have to fix this."</text>')
    reg("Therapist", rect_d(230, 50, 140, 330))
    reg("Client", rect_d(580, 60, 160, 260))
    reg("Transference", "M690,92 C600,40 470,36 356,62 L364,84 C470,72 600,76 686,112 Z")
    reg("Countertransference", "M356,190 C470,216 580,212 662,176 L668,198 C580,236 470,240 360,212 Z")
    o.append(lbl("Therapist", 300, 438, anchor="middle", size=15, sub="more power; responsible for boundaries"))
    o.append(lbl("Client", 690, 438, anchor="middle", size=15, sub="vulnerable: undressed, trusting"))
    o.append(lbl("Transference", 520, 36, anchor="middle", size=14, sub="client projects feelings onto the therapist", plate=True))
    o.append(lbl("Countertransference", 470, 248, anchor="middle", size=14, sub="therapist's own feelings affect the relationship", plate=True))
    o.append(f'<text x="{W/2}" y="{H-12}" text-anchor="middle" font-size="12" fill="#555">Both are normal. Recognize them, stay professional and non-judgmental, and never act on them.</text>')
    return svg(W, H, "\n".join(o), "Power differential, transference and countertransference", defs=str(D))


def scope_vignette(D, kind, x, y, w, h):
    """Small illustrated scene inside a flowchart node."""
    cp = D.clip(f"M{x},{y} h{w} v{h} h{-w} Z")
    o = [room(D, w, y + h, y + h - 18, x, y)]
    if kind == "ask":
        o.append(table_side(D, x + 130, y + 82, w - 150, y + h - 4))
        o.append(seated_client(D, (x + w * .72, y + 72), .32, facing=-1))
        o.append(bubble(x + 16, y + 10, 92, 34, (x + w * .5, y + 52)) + f'<text x="{x+62}" y="{y+32}" text-anchor="middle" font-size="12" fill="#444">"Can you…?"</text>')
    elif kind == "think":
        th, wr = standing_therapist(D, (x + w * .36, y + 64), .46, arm=(14, 150))
        o.append(th)
        icons = [("#7a5b40", "law"), ("#2f6f6a", "scope"), ("#b5493f", "training")]
        for k, (c, t) in enumerate(icons):
            bx = x + w * .55 + k * 44
            o.append(f'<rect x="{bx}" y="{y+30}" width="34" height="44" rx="3" fill="{c}" stroke="#333" stroke-width=".8"/><rect x="{bx+4}" y="{y+34}" width="26" height="36" rx="2" fill="#fffdf8" opacity=".92"/>'
                     f'<path d="M{bx+8},{y+44} h18 M{bx+8},{y+50} h18 M{bx+8},{y+56} h12" stroke="#9aa1a8"/><text x="{bx+17}" y="{y+90}" text-anchor="middle" font-size="10" fill="#555">{t}</text>')
    elif kind == "yes":
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f3ede5"/>')
        back, lm = prone_back(D, x + 50, y + h / 2 + 4, .42)
        o.append(back)
        for sg in (-1, 1):
            o.append(hand(D, (lm["mid"][0] + 30, lm["mid"][1] + sg * 13), ang=-90, s=.42, view="dorsal", flip=(sg < 0)))
        o.append(f'<circle cx="{x+w-26}" cy="{y+24}" r="14" fill="#2e8b57"/><path d="M{x+w-33},{y+24} l5,6 l10,-12" stroke="#fff" stroke-width="3" fill="none"/>')
    elif kind == "refer":
        th, wr = standing_therapist(D, (x + w * .3, y + 60), .46, arm=(70, 84))
        o.append(th)
        o.append(f'<g transform="translate({2*(x + w*.72):.1f},0) scale(-1,1)">' + side_bust(D, (x + w * .72, y + 66), .5, hair="#7b4b2a", long_hair=True) + "</g>")
        o.append(f'<rect x="{wr[0]+2:.0f}" y="{wr[1]-12:.0f}" width="26" height="16" rx="2" fill="#fff" stroke="#888" transform="rotate(-8 {wr[0]:.0f} {wr[1]:.0f})"/><path d="M{wr[0]+6:.0f},{wr[1]-6:.0f} h14" stroke="#c0392b" stroke-width="2"/>')
    return f'<g clip-path="{cp}">{"".join(o)}</g>'


def eth_scope_flow():
    D = Defs("sf")
    W, H = 960, 600
    o = []
    def node(x, y, w, h, kind, title, sub, fill="#fff", stroke="#d8d1c7"):
        r = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>']
        reg(title, rect_d(x, y, w, h))
        r.append(scope_vignette(D, kind, x + 8, y + 8, w - 16, 104))
        r.append(lbl(title, x + w / 2, y + 118, anchor="middle", size=14, sub=sub))
        return "".join(r)
    o.append(node(330, 14, 300, 172, "ask", "Client request or finding", "a technique, advice, or a symptom"))
    o.append(path_arrow([(480, 188), (480, 214)]))
    o.append(node(290, 218, 380, 172, "think", "Is it within your scope, training and state law?", "and safe for this client today?", fill="#fffaf2", stroke="#d9772b"))
    o.append(path_arrow([(380, 392), (250, 418)]))
    o.append(path_arrow([(580, 392), (710, 418)]))
    o.append(node(60, 420, 320, 172, "yes", "Yes: proceed", "informed consent, check in, document", fill="#eef7f1", stroke="#2e8b57"))
    o.append(node(580, 420, 320, 172, "refer", "No or unsure: don't do it", "explain kindly and refer to a provider", fill="#fbeeee", stroke="#c0392b"))
    o.append(f'<text x="480" y="520" text-anchor="middle" font-size="12" fill="#555">Massage therapists don\'t diagnose.</text><text x="480" y="538" text-anchor="middle" font-size="12" fill="#555">Scope differs by state, so check your</text><text x="480" y="556" text-anchor="middle" font-size="12" fill="#555">board\'s rules, and refer when a client</text><text x="480" y="574" text-anchor="middle" font-size="12" fill="#555">needs more than massage.</text>')
    return svg(W, H, "\n".join(o), "Scope of practice decision", defs=str(D))


def cabinet(D, x, y, w, h):
    met = D.lin([(0, "#7f8891", None), (.5, "#c3c9cf", None), (1, "#737c85", None)], x, 0, x + w, 0)
    dr = D.lin([(0, "#c9cfd5", None), (1, "#9aa3ab", None)], 0, y, 0, y + h / 3)
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{met}" stroke="#5d656d"/>']
    for k in range(3):
        yy = y + 10 + k * (h - 14) / 3
        o.append(f'<rect x="{x+8}" y="{yy:.0f}" width="{w-16}" height="{(h-14)/3-8:.0f}" rx="3" fill="{dr}" stroke="#6b737b"/>'
                 f'<rect x="{x+w/2-16}" y="{yy+12:.0f}" width="32" height="7" rx="3" fill="#5d656d"/>')
    o.append(f'<circle cx="{x+w-18}" cy="{y+20}" r="6" fill="#d8b44a" stroke="#7c6420"/><rect x="{x+w-19}" y="{y+17}" width="2" height="6" fill="#7c6420"/>')
    return "".join(o)


def paper(D, x, y, w, h, rot=0, lines=5):
    g = D.lin([(0, "#ffffff", None), (1, "#ece7df", None)], x, y, x, y + h)
    ln = "".join(f'<path d="M{x+10},{y+16+k*12} h{w-20 - (18 if k == lines-1 else 0)}" stroke="#a9b0b7" stroke-width="1.4"/>' for k in range(lines))
    return f'<g transform="rotate({rot} {x+w/2} {y+h/2})"><rect x="{x+3}" y="{y+4}" width="{w}" height="{h}" fill="#000" opacity=".12"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{g}" stroke="#c9c2b8"/>{ln}'


def eth_confidentiality():
    D = Defs("cf")
    W, H = 960, 600
    o = []
    # top: client information locked away
    o.append(f'<rect x="300" y="12" width="360" height="190" rx="14" fill="#f6f1ea" stroke="#d8d1c7"/>')
    o.append(cabinet(D, 326, 40, 110, 150))
    fg = D.lin([(0, "#f2c879", None), (1, "#d9a441", None)], 0, 60, 0, 150)
    o.append(f'<path d="M462,62 h50 l8,10 h102 v96 h-160 Z" fill="{fg}" stroke="#a87b2a"/><rect x="474" y="82" width="132" height="76" fill="#fffdf8" stroke="#d8d1c7"/>')
    o.append(f'<path d="M486,100 h100 M486,114 h86 M486,128 h100 M486,142 h60" stroke="#9aa1a8" stroke-width="1.6"/><text x="540" y="78" text-anchor="middle" font-size="10" font-weight="700" fill="#6b4c12">CONFIDENTIAL</text>')
    o.append(f'<text x="541" y="186" text-anchor="middle" font-size="15" font-weight="700" fill="#222">Client information</text><text x="541" y="200" text-anchor="middle" font-size="11" fill="#555">identity, health history, notes</text>')
    o.append(f'<text x="480" y="232" text-anchor="middle" font-size="14" font-weight="600" fill="#333">Kept private, in conversation, records and advertising, unless:</text>')
    for x2 in (170, 480, 790):
        o.append(path_arrow([(480, 240), ((480 + x2) / 2, 252), (x2, 268)], w=2.6))
    cards = [(30, "The client asks in writing", "a signed release names who gets what"), (340, "It is medically necessary", "e.g. emergency care"), (650, "The law requires it", "e.g. a court order, mandated reports")]
    for i, (x, t, sb) in enumerate(cards):
        o.append(f'<rect x="{x}" y="272" width="280" height="230" rx="12" fill="#fff" stroke="#d8d1c7" stroke-width="1.5"/>')
        reg(t, rect_d(x, 272, 280, 230))
        art = []
        if i == 0:
            art.append(paper(D, x + 80, 290, 120, 150, -4, 6) + '<text x="{0}" y="{1}" font-size="10" font-weight="700" fill="#444">RELEASE FORM</text>'.format(x + 90, 304) +
                       f'<path d="M{x+96},{420} c10,-14 18,6 28,-8 s14,8 24,-4" stroke="#1f3f8a" stroke-width="1.8" fill="none"/><path d="M{x+92},{426} h80" stroke="#777"/></g>')
            pen = D.lin([(0, "#1d3d7a", None), (.5, "#3e6fc4", None), (1, "#1d3d7a", None)], 0, 0, 0, 10)
            art.append(f'<g transform="rotate(-38 {x+190} {400})"><rect x="{x+150}" y="395" width="86" height="10" rx="5" fill="{pen}"/><path d="M{x+150},395 l-14,5 l14,5 Z" fill="#c9cfd5"/><rect x="{x+214}" y="393" width="4" height="14" fill="#c9a23a"/></g>')
        elif i == 1:
            body = D.lin([(0, "#ffffff", None), (1, "#d9dee5", None)], 0, 330, 0, 420)
            art.append(f'<path d="M{x+40},{420} V352 q0,-10 10,-10 H{x+170} l40,34 q8,6 8,16 V{420} Z" fill="{body}" stroke="#8d969f" stroke-width="1.4"/>')
            art.append(f'<path d="M{x+178},{350} l30,26 h-30 Z" fill="#a9c7dc" stroke="#8d969f"/><rect x="{x+40}" y="394" width="178" height="9" fill="#d9772b"/>')
            art.append(f'<rect x="{x+120}" y="330" width="28" height="12" rx="3" fill="#e74c3c"/><rect x="{x+60}" y="358" width="40" height="26" rx="2" fill="#a9c7dc" stroke="#8d969f"/>')
            art.append(f'<text x="{x+130}" y="386" text-anchor="middle" font-size="11" font-weight="700" fill="#c0392b">AMBULANCE</text>')
            for wx in (x + 78, x + 190):
                art.append(f'<circle cx="{wx}" cy="424" r="16" fill="#2c2f33"/><circle cx="{wx}" cy="424" r="7" fill="#9aa1a8"/>')
            art.append(f'<path d="M{x+20},440 H{x+260}" stroke="#bbb"/>')
        else:
            art.append(paper(D, x + 46, 292, 120, 150, 3, 7) + f'<text x="{x+106}" y="306" text-anchor="middle" font-size="10" font-weight="700" fill="#444">COURT ORDER</text><circle cx="{x+138}" cy="420" r="11" fill="none" stroke="#b5493f" stroke-width="2"/></g>')
            wd = D.lin([(0, "#8b5a32", None), (.5, "#b27a4a", None), (1, "#6e4424", None)], 0, 360, 0, 392)
            art.append(f'<g transform="rotate(-28 {x+200} {380})"><rect x="{x+168}" y="362" width="66" height="30" rx="6" fill="{wd}" stroke="#4e2f17"/><rect x="{x+176}" y="358" width="8" height="38" rx="2" fill="#6e4424"/><rect x="{x+218}" y="358" width="8" height="38" rx="2" fill="#6e4424"/><rect x="{x+196}" y="392" width="10" height="70" rx="4" fill="{wd}" stroke="#4e2f17"/></g>')
            art.append(f'<ellipse cx="{x+200}" cy="452" rx="40" ry="9" fill="#6e4424"/><ellipse cx="{x+200}" cy="448" rx="40" ry="9" fill="#9a6a3e"/>')
        o.append("".join(art))
        o.append(lbl(t, x + 140, 470, anchor="middle", size=14, sub=sb))
    reg("Records: store securely; NCBTMB says keep at least 4 years, then dispose securely", rect_d(326, 40, 110, 150))
    reg("HIPAA applies only to covered entities, such as providers who bill health plans electronically", rect_d(462, 62, 160, 106))
    o.append(lbl("Records: store securely; NCBTMB says keep at least 4 years, then dispose securely", 60, 540))
    o.append(lbl("HIPAA applies only to covered entities, such as providers who bill health plans electronically", 60, 572))
    return svg(W, H, "\n".join(o), "Confidentiality and its exceptions", defs=str(D))


# ---------------------------------------------------------------- path-endangerment on public-domain muscle plates
def zone(D, x, y, rx, ry=None, cls=""):
    ry = ry or rx
    g = D.rad([(0, "#e0262b", .75), (.6, "#e0262b", .45), (1, "#e0262b", 0)], x, y, max(rx, ry))
    return (f'<g class="ez {cls}"><ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{g}"/>'
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx*.62:.1f}" ry="{ry*.62:.1f}" fill="none" stroke="#fff" stroke-width="1.6" stroke-dasharray="3 3"/></g>')


def path_endangerment():
    D = Defs("pe")
    W, H = 1180, 650
    o = []
    # front plate: 560 x 948 px, back plate: 560 x 743 px
    fx, fy, fw = 250, 20, 318; fs = fw / 560
    bx, by, bw = 600, 60, 300; bs = bw / 560
    o.append(f'<rect x="{fx-6}" y="{fy-6}" width="{fw+12}" height="{948*fs+12:.0f}" rx="12" fill="#fbf9f6" stroke="#e2dbd0"/>')
    o.append(f'<image href="data/images/wikimedia/muscles-front.webp" x="{fx}" y="{fy}" width="{fw}" height="{948*fs:.1f}"/>')
    o.append(f'<rect x="{bx-6}" y="{fy-6}" width="{bw+12}" height="{948*fs+12:.0f}" rx="12" fill="#fff" stroke="#e2dbd0"/>')
    o.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{743*bs:.1f}" fill="#fff"/>')
    o.append(f'<image href="data/images/wikimedia/muscles-back.webp" x="{bx}" y="{by}" width="{bw}" height="{743*bs:.1f}"/>')
    F = lambda x, y: (fx + x * fs, fy + y * fs)
    B = lambda x, y: (bx + x * bs, by + y * bs)
    front = [("Anterior triangle of the neck", (266, 138), 10, 14, 60),
             ("Posterior triangle of the neck", (316, 156), 12, 9, 100),
             ("Axilla", (190, 250), 12, 16, 170),
             ("Antecubital fossa (inner elbow)", (154, 322), 12, 12, 250),
             ("Xiphoid process", (280, 280), 10, 10, 330),
             ("Femoral triangle", (246, 462), 18, 22, 410)]
    for name, (x, y), rx, ry, ly in front:
        cx, cy = F(x, y)
        o.append(zone(D, cx, cy, rx * fs * 1.6, ry * fs * 1.6))
        reg(name, ell_d(cx, cy, rx * fs * 1.6, ry * fs * 1.6))
        o.append(lbl(name, 236, ly, px=cx, py=cy, anchor="end"))
    back = [("Occipital nerves (below the skull)", (256, 34), 20, 10, 0),
            ("Cubital tunnel (ulnar nerve, elbow)", (394, 198), 11, 11, 0),
            ("Kidney area (below the 12th rib)", (290, 232), 18, 16, 0),
            ("Popliteal fossa (back of the knee)", (290, 488), 15, 14, 0)]
    # cover the small printed labels on the old plate
    for x0, y0, x1, y1 in ((146, 254, 198, 270), (22, 262, 52, 292), (472, 268, 498, 292)):
        a0, b0 = B(x0, y0); a1, b1 = B(x1, y1)
        o.append(f'<rect x="{a0:.1f}" y="{b0:.1f}" width="{a1-a0:.1f}" height="{b1-b0:.1f}" fill="#fff"/>')
    for name, (x, y), rx, ry, ly in back:
        cx, cy = B(x, y)
        o.append(zone(D, cx, cy, rx * bs * 1.6, ry * bs * 1.6))
        reg(name, ell_d(cx, cy, rx * bs * 1.6, ry * bs * 1.6))
    cx, cy = B(232, 232)
    o.append(zone(D, cx, cy, 18 * bs * 1.6, 16 * bs * 1.6))
    # back labels sit on a white plate at the right edge of the back figure
    for k, (name, (x, y), rx, ry, ly) in enumerate(back):
        cx, cy = B(x, y)
        o.append(lbl(name, bx + bw + 24, (80, 190, 250, 360)[k], px=cx, py=cy))
    o.append(f'<text x="{fx+fw/2}" y="{fy+948*fs+24:.0f}" text-anchor="middle" font-size="13" font-weight="600" fill="#444">Front</text>')
    o.append(f'<text x="{bx+bw/2}" y="{fy+948*fs+24:.0f}" text-anchor="middle" font-size="13" font-weight="600" fill="#444">Back</text>')
    o.append(f'<text x="{W/2}" y="{H-28}" text-anchor="middle" font-size="12" fill="#555">Not no-touch zones: use broad, flat, light pressure and avoid sustained or sharp pressure.</text>')
    o.append(f'<text x="{W/2}" y="{H-10}" text-anchor="middle" font-size="10.5" fill="#777">Muscle plates: Mikael Häggström (front) and after Gray\'s Anatomy (back), public domain, via Wikimedia Commons.</text>')
    css = RM % ".ez{animation:ezp 2.4s ease-in-out infinite}@keyframes ezp{50%{opacity:.55}}"
    return svg(W, H, "\n".join(o), "Endangerment sites, front and back", defs=str(D), css=css)


# ---------------------------------------------------------------- ap-directional on the public-domain muscle plate
def ap_directional():
    D = Defs("ad")
    W, H = 960, 640
    ix, iy, iw = 330, 16, 330; k = iw / 560
    P = lambda x, y: (ix + x * k, iy + y * k)
    o = [f'<rect x="{ix-8}" y="{iy-6}" width="{iw+16}" height="{948*k+12:.0f}" rx="12" fill="#fbf9f6" stroke="#e2dbd0"/>',
         f'<image href="data/images/wikimedia/muscles-front.webp" x="{ix}" y="{iy}" width="{iw}" height="{948*k:.1f}"/>']
    top, bot = P(280, 8), P(280, 944)
    o.append(f'<path d="M{top[0]:.1f},{top[1]:.1f} V{bot[1]:.1f}" stroke="#1f4f8a" stroke-width="2" stroke-dasharray="7 5"/>')
    reg("Midline", rect_d(top[0] - 8, top[1], 16, bot[1] - top[1]))
    # superior / inferior along the right side of the body
    a, b = P(490, 330), P(490, 40)
    o.append(path_arrow([a, b], w=4)); reg("Superior (cranial)", rect_d(b[0] - 12, b[1], 24, a[1] - b[1]))
    a, b = P(490, 580), P(490, 900)
    o.append(path_arrow([a, b], w=4)); reg("Inferior (caudal)", rect_d(a[0] - 12, a[1], 24, b[1] - a[1]))
    # medial / lateral at the right thigh (viewer's right)
    th = P(330, 520)
    a, b = th, P(290, 520)
    o.append(path_arrow([a, b], w=4)); reg("Medial: toward the midline", rect_d(b[0], b[1] - 12, a[0] - b[0], 24))
    a, b = P(346, 520), P(470, 520)
    o.append(path_arrow([a, b], w=4)); reg("Lateral: away from the midline", rect_d(a[0], a[1] - 12, b[0] - a[0], 24))
    # proximal / distal along the viewer's left arm
    el = P(150, 322)
    a, b = P(140, 300), P(176, 214)
    o.append(path_arrow([a, b], w=4)); reg("Proximal: nearer the trunk", rect_d(b[0] - 14, b[1], 28, a[1] - b[1]))
    a, b = P(140, 344), P(100, 440)
    o.append(path_arrow([a, b], w=4)); reg("Distal: farther from the trunk", rect_d(b[0] - 14, a[1], 28, b[1] - a[1]))
    o.append(f'<circle cx="{el[0]:.1f}" cy="{el[1]:.1f}" r="5" fill="#fff" stroke="#d9772b" stroke-width="2"/>')
    t = P(280, 8)
    o.append(lbl("Midline", t[0], t[1] + 2, anchor="start"))
    o.append(lbl("Superior (cranial)", P(490, 40)[0] + 40, P(490, 40)[1] + 20, px=P(490, 70)[0], py=P(490, 70)[1]))
    o.append(lbl("Inferior (caudal)", P(490, 900)[0] + 40, P(490, 900)[1] - 20, px=P(490, 860)[0], py=P(490, 860)[1]))
    o.append(lbl("Lateral: away from the midline", P(490, 520)[0] + 40, P(490, 520)[1] - 50, px=P(450, 520)[0], py=P(450, 520)[1]))
    o.append(lbl("Medial: toward the midline", 300, P(300, 520)[1] + 50, px=P(302, 520)[0], py=P(302, 520)[1], anchor="end"))
    o.append(lbl("Proximal: nearer the trunk", 300, P(170, 230)[1] - 40, px=P(166, 236)[0], py=P(166, 236)[1], anchor="end"))
    o.append(lbl("Distal: farther from the trunk", 300, P(110, 420)[1] + 20, px=P(110, 420)[0], py=P(110, 420)[1], anchor="end"))
    o.append(f'<text x="{W/2}" y="{H-46}" text-anchor="middle" font-size="12" fill="#555">Anatomical position: standing, facing forward, arms at the sides, palms forward.</text>')
    o.append(f'<text x="{W/2}" y="{H-28}" text-anchor="middle" font-size="12" fill="#555">Anterior (ventral) = front. Posterior (dorsal) = back. Superficial = near the surface. Deep = farther in.</text>')
    o.append(f'<text x="{W/2}" y="{H-10}" text-anchor="middle" font-size="10.5" fill="#777">Muscle plate: Mikael Häggström, public domain, via Wikimedia Commons; arrows and labels added.</text>')
    return svg(W, H, "\n".join(o), "Anatomical position and directional terms", defs=str(D))


# ---------------------------------------------------------------- prac-hand-hygiene (animated, CDC five steps)
def faucet(D, x, y):
    ch = D.lin([(0, "#7f8891", None), (.45, "#eef1f4", None), (1, "#8d969f", None)], 0, y - 10, 0, y + 12)
    return (f'<rect x="{x-60}" y="{y-34}" width="24" height="40" rx="4" fill="{ch}" stroke="#6b737b"/>'
            f'<path d="M{x-40},{y-22} H{x} q14,0 14,14 V{y+4}" fill="none" stroke="#8d969f" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M{x-40},{y-22} H{x} q14,0 14,14 V{y+4}" fill="none" stroke="#e6eaee" stroke-width="7" stroke-linecap="round" opacity=".8"/>')


def foam(x, y, n, spread, seed):
    import random
    r = random.Random(seed); o = []
    for _ in range(n):
        bx, by, rr = x + r.uniform(-spread, spread), y + r.uniform(-spread * .7, spread * .7), r.uniform(2.5, 7)
        o.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{rr:.1f}" fill="#fff" stroke="#c9d6e2" stroke-width=".8" opacity=".92"/>')
    return "".join(o)


def hands_pair(D, cx, cy, s=1.0, gap=16):
    return (hand(D, (cx - gap, cy + 44 * s), ang=14, s=s, view="dorsal", flip=False)
            + hand(D, (cx + gap, cy + 44 * s), ang=-14, s=s, view="dorsal", flip=True))


def prac_hand_hygiene():
    D = Defs("hh")
    W, H = 980, 358
    PW, PH = 182, 250
    names = [("Wet", "clean running water, then soap"), ("Lather", "backs, between fingers, nails"),
             ("Scrub at least 20 seconds", "hum Happy Birthday twice"), ("Rinse", "well, under running water"),
             ("Dry", "clean towel or air dry")]
    o = []
    water = D.lin([(0, "#bfe3f7", .9), (.5, "#e9f6fd", .95), (1, "#9fd0ee", .9)], 0, 0, 14, 0, user=False)
    for i in range(5):
        x = 14 + i * 192; y = 16
        cp, fr = panel_frame(D, x, y, PW, PH)
        cx = x + PW / 2
        art = [f'<rect x="{x}" y="{y}" width="{PW}" height="{PH}" fill="#eef1f4"/>']
        art.append(f'<rect x="{x}" y="{y}" width="{PW}" height="{PH}" fill="url(#hhtile)"/>')
        sink = D.lin([(0, "#ffffff", None), (1, "#cfd7df", None)], 0, y + 200, 0, y + 250)
        art.append(f'<path d="M{x-4},{y+206} H{x+PW+4} L{x+PW-14},{y+250} H{x+14} Z" fill="{sink}" stroke="#aeb8c2"/>')
        if i in (0, 3):
            art.append(faucet(D, cx - 20, y + 40))
            art.append(f'<rect class="hh-w" x="{cx-12}" y="{y+46}" width="12" height="150" fill="{water}" opacity=".85"/>')
        if i == 4:
            tw = D.lin([(0, "#9fc3d6", None), (.5, "#d9ecf5", None), (1, "#88b0c6", None)], x, 0, x + PW, 0)
        art.append(hands_pair(D, cx, y + 86, 1.05, gap=30 if i in (0, 3, 4) else 22))
        if i == 0:
            art.append("".join(f'<circle cx="{cx+r:.0f}" cy="{y+110+k*9}" r="2.2" fill="#9fd0ee"/>' for k, r in enumerate((-30, 22, -14, 30, 6))))
        if i == 1:
            bt = D.lin([(0, "#6aa98f", None), (.5, "#a8dcc6", None), (1, "#5c9480", None)], x + 16, 0, x + 50, 0)
            art.append(f'<rect x="{x+16}" y="{y+120}" width="34" height="60" rx="8" fill="{bt}" stroke="#3f7a65"/><rect x="{x+28}" y="{y+100}" width="10" height="22" fill="#e6eaee" stroke="#8d969f"/><rect x="{x+28}" y="{y+96}" width="22" height="7" rx="2" fill="#e6eaee" stroke="#8d969f"/>')
            art.append(foam(cx, y + 130, 22, 30, 1))
        if i == 2:
            art.append(foam(cx, y + 124, 34, 38, 2))
            art.append(f'<g transform="translate({x+PW-38},{y+36})"><circle r="24" fill="#fff" stroke="#d8d1c7" stroke-width="2"/><circle class="hh-t" r="19" fill="none" stroke="#d9772b" stroke-width="5" stroke-dasharray="119.4" stroke-dashoffset="0" transform="rotate(-90)"/><text y="5" text-anchor="middle" font-size="13" font-weight="700" fill="#333">20s</text></g>')
            art.append(path_arrow([(cx - 40, y + 186), (cx - 10, y + 196), (cx + 30, y + 186)], w=3))
        if i == 3:
            art.append(foam(cx, y + 170, 10, 34, 3))
        if i == 4:
            art.append(f'<path d="{smooth([(x+20, y+132), (cx, y+118), (x+PW-20, y+132), (x+PW-14, y+204), (cx, y+214), (x+14, y+204)])}" fill="{tw}" stroke="#6e98ae"/>')
            art.append("".join(f'<path d="M{x+22},{y+150+k*14} Q{cx},{y+140+k*14} {x+PW-22},{y+150+k*14}" stroke="#ffffff" stroke-width="1.6" fill="none" opacity=".7"/>' for k in range(4)))
        cls = f' class="s{i+1}"' if i else ""
        o.append(f'<g{cls}>{fr}<g clip-path="{cp}">{"".join(art)}</g>')
        reg(names[i][0], rect_d(x, y, PW, PH))
        o.append(lbl(names[i][0], cx, y + PH + 6, anchor="middle", size=14, sub=names[i][1]) + "</g>")
        if i < 4:
            o.append(f'<g class="s{i+2}">' + path_arrow([(x + PW + 1, y + 130), (x + PW + 10, y + 130)], w=2.5) + "</g>")
    D.raw('<pattern id="hhtile" width="30" height="30" patternUnits="userSpaceOnUse"><path d="M30,0 V30 H0" fill="none" stroke="#dfe4e9" stroke-width="1.5"/></pattern>')
    o.append(f'<text x="{W/2}" y="{H-12}" text-anchor="middle" font-size="12" fill="#555">CDC: follow these five steps every time. No soap and water? Use a hand sanitizer with at least 60% alcohol.</text>')
    css = RM % (".hh-w{animation:hhw .6s linear infinite}@keyframes hhw{50%{opacity:.7}}"
                ".hh-t{animation:hht 20s linear infinite}@keyframes hht{from{stroke-dashoffset:119.4}to{stroke-dashoffset:0}}")
    return svg(W, H, "\n".join(o), "Handwashing: the CDC's five steps", defs=str(D), css=css, steps=5, cls="an-hh")


# ---------------------------------------------------------------- ben-lymph-flow (animated) on the PD muscle plate
def ben_lymph_flow():
    D = Defs("lf")
    W, H = 960, 640
    ix, iy, iw = 300, 16, 330; k = iw / 560
    P = lambda x, y: (ix + x * k, iy + y * k)
    o = [f'<rect x="{ix-8}" y="{iy-6}" width="{iw+16}" height="{948*k+12:.0f}" rx="12" fill="#fbf9f6" stroke="#e2dbd0"/>',
         f'<image href="data/images/wikimedia/muscles-front.webp" x="{ix}" y="{iy}" width="{iw}" height="{948*k:.1f}" opacity=".55"/>']
    LY = "#1f8a5b"
    def flow(pts):
        d = smooth([P(*p) for p in pts], False)
        return (f'<path d="{d}" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".8"/>'
                f'<path class="lf-f" d="{d}" fill="none" stroke="{LY}" stroke-width="3" stroke-dasharray="7 7" stroke-linecap="round"/>')
    paths = [[(100, 430), (130, 360), (160, 300), (190, 252)], [(190, 252), (228, 214), (256, 180)],
             [(460, 430), (430, 360), (400, 300), (370, 252)], [(370, 252), (334, 214), (306, 180)],
             [(255, 900), (250, 760), (244, 600), (240, 462)], [(320, 900), (316, 760), (316, 600), (320, 462)],
             [(240, 462), (262, 410), (284, 368)], [(320, 462), (300, 410), (286, 368)],
             [(284, 368), (282, 300), (288, 230), (306, 180)],
             [(266, 70), (258, 120), (256, 150), (256, 180)], [(296, 70), (302, 120), (305, 150), (306, 180)]]
    for pts in paths:
        o.append(flow(pts))
    def nodes(x, y, n, sd):
        import random
        r = random.Random(sd); g = []
        for _ in range(n):
            cx, cy = P(x + r.uniform(-12, 12), y + r.uniform(-12, 12))
            gr = D.rad([(0, "#bff0d4", None), (.6, "#4fb985", None), (1, "#1f7a50", None)], cx - 1.5, cy - 1.5, 6)
            g.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{r.uniform(3.5, 5.5):.1f}" ry="{r.uniform(2.8, 4.2):.1f}" fill="{gr}" stroke="#155c3c" stroke-width=".7"/>')
        return "".join(g)
    groups = {"Cervical nodes": [(256, 150), (306, 150)], "Axillary nodes": [(190, 252), (370, 252)], "Inguinal nodes": [(240, 462), (320, 462)]}
    for name, pts in groups.items():
        for j, (x, y) in enumerate(pts):
            o.append(nodes(x, y, 6, hash(name) % 97 + j))
        a = P(*pts[0]); b = P(*pts[1])
        reg(name, ell_d(a[0], a[1], 14, 14) + " " + ell_d(b[0], b[1], 14, 14))
    # venous angles (terminus): where the ducts empty into the veins at the base of the neck
    for x, y in ((256, 182), (306, 182)):
        c = P(x, y)
        o.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="9" fill="#2b59c3" opacity=".25"/><circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="5" fill="#2b59c3" stroke="#fff" stroke-width="1.5"/>')
    a, b = P(256, 182), P(306, 182)
    reg("Terminus (venous angles)", ell_d(a[0], a[1], 12, 12) + " " + ell_d(b[0], b[1], 12, 12))
    c = P(284, 368)
    o.append(f'<ellipse cx="{c[0]:.1f}" cy="{c[1]:.1f}" rx="5" ry="8" fill="#7cc9a0" stroke="#155c3c"/>')
    a = P(256, 182); b = P(306, 182)
    o.append(lbl("Terminus (venous angles)", 660, 70, px=b[0], py=b[1], sub="lymph returns to the blood here"))
    o.append(lbl("Cervical nodes", 280, 110, px=P(256, 150)[0], py=P(256, 150)[1], anchor="end", sub="neck"))
    o.append(lbl("Axillary nodes", 280, 240, px=P(190, 252)[0], py=P(190, 252)[1], anchor="end", sub="armpit"))
    o.append(lbl("Inguinal nodes", 280, 330, px=P(240, 462)[0], py=P(240, 462)[1], anchor="end", sub="groin"))
    tx = P(286, 280)
    o.append(f'<path d="M{tx[0]:.1f},{tx[1]:.1f} L660,240" stroke="#777" stroke-width="1"/><text x="666" y="244" font-size="12" fill="#444">thoracic duct: legs, abdomen,</text><text x="666" y="260" font-size="12" fill="#444">left arm and left head (most of the body)</text>')
    rd = P(250, 192)
    o.append(f'<path d="M{rd[0]:.1f},{rd[1]:.1f} L284,420" stroke="#777" stroke-width="1"/><text x="280" y="432" text-anchor="end" font-size="12" fill="#444">right lymphatic duct: right arm,</text><text x="280" y="448" text-anchor="end" font-size="12" fill="#444">right chest and right side of the head</text>')
    o.append(f'<text x="{W/2}" y="{H-28}" text-anchor="middle" font-size="12" fill="#555">Superficial lymph moves one way, from the limbs toward node groups and on to the base of the neck.</text>')
    o.append(f'<text x="{W/2}" y="{H-10}" text-anchor="middle" font-size="10.5" fill="#777">Muscle plate: Mikael Häggström, public domain, via Wikimedia Commons, faded; nodes, flow lines and labels added.</text>')
    css = RM % ".lf-f{animation:lff 1.4s linear infinite}@keyframes lff{to{stroke-dashoffset:-28}}"
    return svg(W, H, "\n".join(o), "Superficial lymph flow toward the terminus", defs=str(D), css=css)


# ---------------------------------------------------------------- ap-heart-flow (animated), frontal section
def ap_heart_flow():
    D = Defs("hf")
    W, H = 960, 640
    o = []
    BL, RD = "#3f63a8", "#c33a3f"
    # lungs
    for sg, cx in ((-1, 170), (1, 790)):
        lg = D.rad([(0, "#f6c9c4", None), (.7, "#e69b95", None), (1, "#c8746f", None)], cx, 300, 150)
        pts = [(cx - sg * 60, 120), (cx + sg * 40, 140), (cx + sg * 100, 240), (cx + sg * 110, 400), (cx + sg * 80, 470), (cx - sg * 20, 480), (cx - sg * 80, 440), (cx - sg * 90, 300), (cx - sg * 80, 180)]
        o.append(f'<path d="{smooth(pts)}" fill="{lg}" stroke="#b5655f" stroke-width="1.4"/>')
        import random
        r = random.Random(cx)
        o.append("".join(f'<circle cx="{cx + r.uniform(-70, 80) * (1 if sg > 0 else -1):.0f}" cy="{r.uniform(170, 440):.0f}" r="{r.uniform(3, 7):.1f}" fill="none" stroke="#c97a74" stroke-width=".8" opacity=".6"/>' for _ in range(40)))
        o.append(f'<path d="M{cx - sg * 70},{300} C{cx},{280} {cx + sg * 40},{240} {cx + sg * 70},{200} M{cx - sg * 70},{310} C{cx},{330} {cx + sg * 40},{380} {cx + sg * 70},{420}" stroke="#b5655f" stroke-width="2" fill="none" opacity=".7"/>')
    reg("Lungs", rect_d(70, 120, 210, 370) + " " + rect_d(680, 120, 210, 370))
    # great vessels behind the heart
    def tube(pts, w, col, cls=""):
        d = smooth(pts, False)
        dark = "#24396a" if col == BL else "#8a2026"
        return (f'<path d="{d}" fill="none" stroke="{dark}" stroke-width="{w+3}" stroke-linecap="round"/>'
                f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
                f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{w*.22:.1f}" stroke-linecap="round" opacity=".25" transform="translate(-{w*.18:.1f},0)"/>'
                f'<path class="hf-f" d="{d}" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="3 14" stroke-linecap="round" opacity=".9"/>')
    svc = [(400, 110), (400, 200), (405, 268)]
    ivc = [(395, 535), (398, 480), (405, 420)]
    o.append(tube(svc, 36, BL)); o.append(tube(ivc, 38, BL))
    pa = [(450, 380), (462, 300), (470, 220), (440, 200), (330, 260), (260, 300)]
    pa2 = [(470, 222), (520, 196), (640, 250), (700, 300)]
    o.append(tube(pa, 30, BL)); o.append(tube(pa2, 26, BL))
    pv = [(260, 330), (360, 330), (540, 300)]
    pv2 = [(700, 330), (630, 320), (580, 300)]
    o.append(tube(pv, 16, RD)); o.append(tube(pv2, 16, RD))
    ao = [(520, 360), (505, 260), (500, 170), (540, 120), (610, 130), (630, 190), (635, 300)]
    o.append(tube(ao, 34, RD))
    # heart muscle
    hp = [(420, 250), (520, 236), (590, 262), (620, 330), (600, 430), (530, 530), (500, 560), (470, 520), (400, 450), (370, 370), (380, 290)]
    hg = D.rad([(0, "#c4555a", None), (.6, "#9e2f37", None), (1, "#6e1a22", None)], 470, 330, 230, 430, 310)
    o.append(f'<path d="{smooth(hp)}" fill="{hg}" stroke="#5a141a" stroke-width="1.6"/>')
    # chambers (blood)
    ra = [(395, 290), (450, 280), (470, 330), (450, 372), (405, 376), (388, 340)]
    rv = [(420, 392), (470, 380), (494, 420), (490, 490), (474, 505), (430, 450)]
    la = [(520, 276), (580, 280), (594, 320), (570, 350), (522, 346), (508, 312)]
    lv = [(512, 372), (565, 366), (585, 410), (560, 480), (515, 528), (500, 470)]
    for pts, col in ((ra, BL), (rv, BL), (la, RD), (lv, RD)):
        c = D.rad([(0, "#7f9ad6" if col == BL else "#e86a6e", None), (1, col, None)], sum(p[0] for p in pts) / len(pts) - 6, sum(p[1] for p in pts) / len(pts) - 8, 50)
        o.append(f'<path d="{smooth(pts)}" fill="{c}" stroke="#4a1016" stroke-width="1.4"/>')
    for x1, y1, x2, y2 in ((420, 378, 462, 382), (518, 356, 562, 360)):
        o.append(f'<path d="M{x1},{y1} q{(x2-x1)/2},14 {x2-x1},{y2-y1}" stroke="#f4e6d8" stroke-width="3" fill="none"/>')
    # flow arrows inside the heart
    o.append(path_arrow([(425, 320), (430, 360), (452, 420), (470, 460), (468, 420), (458, 380)], color="#c9d6f2", w=3))
    o.append(path_arrow([(548, 300), (545, 350), (540, 420), (520, 480), (530, 420), (520, 372)], color="#ffd2d2", w=3))
    # labels
    L = [("Vena cavae", 340, 120, 400, 150, "end", "from the body (low-oxygen)", [svc, ivc]),
         ("Right atrium", 340, 300, 420, 330, "end", None, None),
         ("Right ventricle", 340, 470, 450, 460, "end", None, None),
         ("Pulmonary artery", 300, 230, 380, 240, "end", "to the lungs", None),
         ("Pulmonary veins", 650, 380, 600, 316, "start", "from the lungs (oxygen-rich)", None),
         ("Left atrium", 650, 300, 570, 310, "start", None, None),
         ("Left ventricle", 650, 460, 560, 440, "start", "pumps to the body", None),
         ("Aorta", 660, 150, 610, 140, "start", "to the body", None)]
    regs = {"Vena cavae": rect_d(380, 100, 40, 160) + " " + rect_d(376, 420, 40, 120), "Right atrium": smooth(ra), "Right ventricle": smooth(rv),
            "Pulmonary artery": rect_d(440, 190, 40, 190) + " " + rect_d(260, 200, 200, 90), "Pulmonary veins": rect_d(260, 318, 290, 26) + " " + rect_d(570, 310, 140, 26),
            "Left atrium": smooth(la), "Left ventricle": smooth(lv), "Aorta": rect_d(480, 110, 170, 60) + " " + rect_d(616, 160, 40, 140)}
    for name, tx, ty, px, py, an, sub, _ in L:
        reg(name, regs[name])
        o.append(lbl(name, tx, ty, px=px, py=py, anchor=an, sub=sub, plate=True))
    o.append(lbl("Lungs", 170, 520, anchor="middle", sub="blood picks up oxygen"))
    o.append(f'<text x="{W/2}" y="{H-30}" text-anchor="middle" font-size="12" fill="#555">Body → vena cavae → right atrium → right ventricle → pulmonary artery → lungs → pulmonary veins → left atrium → left ventricle → aorta → body.</text>')
    o.append(f'<text x="{W/2}" y="{H-12}" text-anchor="middle" font-size="11" fill="#777">Front view: the heart\'s right side is on the viewer\'s left. Blue = low-oxygen blood, red = oxygen-rich.</text>')
    css = RM % ".hf-f{animation:hff 1.2s linear infinite}@keyframes hff{to{stroke-dashoffset:-34}}"
    return svg(W, H, "\n".join(o), "Blood flow through the heart", defs=str(D), css=css)


BUILD = {"ben-strokes": ben_strokes, "kin-movements": kin_movements, "kin-planes-motion": kin_planes_motion, "eth-transference": eth_transference, "eth-scope-flow": eth_scope_flow, "eth-confidentiality": eth_confidentiality, "path-endangerment": path_endangerment, "ap-directional": ap_directional, "prac-hand-hygiene": prac_hand_hygiene, "ben-lymph-flow": ben_lymph_flow, "ap-heart-flow": ap_heart_flow}

if __name__ == "__main__":
    want = sys.argv[1:] or list(BUILD)
    for k in want:
        REGS.clear()
        out = BUILD[k]()
        if REGS:
            i = out.index('<g class="lbl"')
            out = out[:i] + "\n".join(REGS) + "\n" + out[i:]
        (OUT / f"{k}.svg").write_text(out, encoding="utf-8")
        print("wrote", k)
