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


# ================================================================ backlog batch (December 2026)
BONE = ("#a8977a", "#cdbf9f", "#ebe2cc", "#fbf7ec")
MUSC = ("#6e1c22", "#9b2f35", "#c4545a", "#e08a8c")


def striations(D, d, cp_d, ang_pts, n=10, col="#6e1c22"):
    cp = D.clip(cp_d)
    (x0, y0), (x1, y1) = ang_pts
    lines = "".join(f'<path d="M{x0:.1f},{y0 + k * 6:.1f} L{x1:.1f},{y1 + k * 6:.1f}" stroke="{col}" stroke-width=".7" opacity=".45"/>' for k in range(-n, n))
    return f'<g clip-path="{cp}">{lines}</g>'


def dumbbell(D, c, ang=0, s=1.0):
    g = D.lin([(0, "#3a3f45", None), (.5, "#8d969f", None), (1, "#2c2f33", None)], 0, c[1] - 14 * s, 0, c[1] + 14 * s)
    return (f'<g transform="rotate({ang:.1f} {c[0]:.1f} {c[1]:.1f})"><rect x="{c[0]-26*s:.1f}" y="{c[1]-3*s:.1f}" width="{52*s:.1f}" height="{6*s:.1f}" fill="#9aa1a8"/>'
            f'<rect x="{c[0]-30*s:.1f}" y="{c[1]-14*s:.1f}" width="{12*s:.1f}" height="{28*s:.1f}" rx="3" fill="{g}"/><rect x="{c[0]+18*s:.1f}" y="{c[1]-14*s:.1f}" width="{12*s:.1f}" height="{28*s:.1f}" rx="3" fill="{g}"/></g>')


def kin_contraction_types():
    D = Defs("ct")
    W, H = 960, 420
    PW, PH = 296, 300
    o = []
    specs = [("Concentric", "muscle shortens: lifting", (10, 140), "up"),
             ("Eccentric", "muscle lengthens under load: lowering", (140, 10), "down"),
             ("Isometric", "tension, no change in length: holding", (90, 90), "hold")]
    css = []
    for i, (name, sub, (a0, a1), kind) in enumerate(specs):
        x = 18 + i * 314; y = 16
        cp, fr = panel_frame(D, x, y, PW, PH)
        sh = (x + 90, y + 70); el = (sh[0] + 4, sh[1] + 110)
        art = [side_bust(D, sh, .82)]
        art.append(limb(D, [sh, (sh[0] + 6, sh[1] + 55), el], [34, 36, 24]))
        # biceps belly: bulges more when short
        bul = {"up": 14, "down": 7, "hold": 12}[kind]
        bp = [(sh[0] + 8, sh[1] + 18), (sh[0] + 14 + bul, sh[1] + 52), (el[0] + 10, el[1] - 12), (el[0] + 2, el[1] - 10), (sh[0] + 2, sh[1] + 50)]
        mg = D.lin([(0, MUSC[1], None), (.5, MUSC[3], None), (1, MUSC[0], None)], sh[0], 0, sh[0] + 26 + bul, 0)
        art.append(f'<path d="{smooth(bp)}" fill="{mg}" stroke="{MUSC[0]}" stroke-width="1" opacity=".92"/>')
        art.append(striations(D, "", smooth(bp), ((sh[0] - 10, sh[1] + 10), (el[0] + 30, el[1] - 20)), 14, "#5a1318"))
        def fore(angle):
            wr = (el[0] + 74 * m.sin(m.radians(angle)), el[1] + 74 * m.cos(m.radians(angle)))
            hd = (wr[0] + 14 * m.sin(m.radians(angle)), wr[1] + 14 * m.cos(m.radians(angle)))
            return (forearm(D, el, wr, .9) + hand(D, wr, _dir_ang(el, wr), .66, view="dorsal", curl=55, spread=.4)
                    + dumbbell(D, hd, -angle, .9))
        if kind != "hold":
            art.append(f'<g opacity=".25">{fore(a0)}</g>')
            art.append(fore(a1))
            art.append(arc_arrow(el[0], el[1], 100, 90 - a0, 90 - a1))
        else:
            art.append(fore(90))
            art.append(f'<rect x="{el[0]+40}" y="{el[1]-70}" width="70" height="22" rx="11" fill="#fff" stroke="#d8d1c7"/><text x="{el[0]+75}" y="{el[1]-55}" text-anchor="middle" font-size="11" fill="#444">held still</text>')
        o.append(fr + f'<g clip-path="{cp}">{"".join(art)}</g>')
        reg(name, rect_d(x, y, PW, PH))
        o.append(lbl(name, x + PW / 2, y + PH + 8, anchor="middle", size=15, sub=sub))
    o.append(f'<text x="{W/2}" y="{H-12}" text-anchor="middle" font-size="12" fill="#555">Biceps brachii shown in red. Eccentric work acts as a brake, as when lowering a weight slowly.</text>')
    return svg(W, H, "\n".join(o), "Concentric, eccentric and isometric contraction", defs=str(D), css=RM % "".join(css))


def asmt_pitting_edema():
    D = Defs("pe2")
    W, H = 960, 400
    PW, PH = 220, 260
    grades = [("1+", "barely visible dent, immediate rebound", 4, "0 s"), ("2+", "deeper dent, slower rebound", 10, ""),
              ("3+", "deeper still, slow rebound", 17, ""), ("4+", "deep dent, over 20 s to rebound", 26, "20+ s")]
    o = []
    for i, (g, sub, dep, t) in enumerate(grades):
        x = 16 + i * 236; y = 16
        cp, fr = panel_frame(D, x, y, PW, PH)
        top = y + 150
        skin = D.lin([(0, SKIN[3], None), (.25, SKIN[2], None), (1, "#e7b9a0", None)], 0, top - 10, 0, y + PH)
        cx = x + PW / 2
        surf = [(x - 10, top), (cx - 48 - dep, top), (cx - 26, top + dep * .6), (cx, top + dep), (cx + 26, top + dep * .6), (cx + 48 + dep, top), (x + PW + 10, top), (x + PW + 10, y + PH + 10), (x - 10, y + PH + 10)]
        art = [f'<rect x="{x}" y="{y}" width="{PW}" height="{PH}" fill="#f3ede5"/>',
               f'<path d="{smooth(surf)}" fill="{skin}" stroke="{OUTL}" stroke-width="1.2"/>']
        art.append(f'<path d="M{x},{top+44} C{x+60},{top+38} {x+140},{top+50} {x+PW},{top+42}" stroke="#e4a58f" stroke-width="1.2" fill="none" opacity=".7"/>')
        sh = D.rad([(0, "#b77d63", .5), (1, "#b77d63", 0)], cx, top + dep * .5, 30 + dep)
        art.append(f'<ellipse cx="{cx}" cy="{top + dep*.5:.1f}" rx="{30+dep}" ry="{6+dep*.5:.1f}" fill="{sh}"/>')
        # thumb lifting away from the dent
        art.append(f'<g class="pe-t">' + limb(D, [(cx + 40, y - 20), (cx + 18, y + 60), (cx + 2, top - 30)], [34, 30, 26]) +
                   f'<ellipse cx="{cx+3}" cy="{top-36}" rx="8" ry="11" fill="#f3d3c6" stroke="#c99a86" stroke-width=".8"/></g>')
        art.append(f'<path d="M{cx-34},{top-14} q-10,-10 0,-22 M{cx+38},{top-14} q10,-10 0,-22" stroke="#d9772b" stroke-width="2" fill="none"/>')
        if t:
            art.append(f'<g transform="translate({x+34},{y+34})"><circle r="20" fill="#fff" stroke="#d8d1c7" stroke-width="2"/><circle r="15" fill="none" stroke="#d9772b" stroke-width="4" stroke-dasharray="{94*(1 if i == 3 else .06):.0f} 94" transform="rotate(-90)"/><text y="4" text-anchor="middle" font-size="10" font-weight="700" fill="#333">{t}</text></g>')
        o.append(fr + f'<g clip-path="{cp}">{"".join(art)}</g>')
        reg(g, rect_d(x, top - 10, PW, 60))
        o.append(lbl(g, cx, y + PH + 8, anchor="middle", size=16, sub=sub))
    o.append(f'<text x="{W/2}" y="{H-28}" text-anchor="middle" font-size="12" fill="#555">Press over a bony area such as the shin, release, and note the depth of the dent and how long it takes to fill back in.</text>')
    o.append(f'<text x="{W/2}" y="{H-10}" text-anchor="middle" font-size="11" fill="#777">Exact millimetres and seconds for 2+ and 3+ vary between sources. Pitting edema is a reason to ask about medical clearance.</text>')
    css = RM % ".pe-t{animation:pet 3s ease-in-out infinite}@keyframes pet{0%,40%{transform:translateY(24px)}70%,100%{transform:translateY(0)}}"
    return svg(W, H, "\n".join(o), "Pitting edema grades", defs=str(D), css=css)


def microbes(x, y, w, h, n, seed):
    import random
    r = random.Random(seed); o = []
    cols = ["#6c9a3a", "#8a5fb0", "#c7763a", "#3f86a8"]
    for _ in range(n):
        bx, by = x + r.uniform(8, w - 8), y + r.uniform(6, h - 6)
        c = r.choice(cols)
        if r.random() < .5:
            o.append(f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{r.uniform(4, 7):.1f}" ry="{r.uniform(2, 3):.1f}" fill="{c}" stroke="#2f2f2f" stroke-width=".4" opacity=".85" transform="rotate({r.uniform(0, 180):.0f} {bx:.1f} {by:.1f})"/>')
        else:
            o.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{r.uniform(2, 3.5):.1f}" fill="{c}" stroke="#2f2f2f" stroke-width=".4" opacity=".85"/>')
    return "".join(o)


def prac_infection_ladder():
    D = Defs("il")
    W, H = 960, 470
    steps = [("Cleaning", "removes visible soil, dirt and some germs", 40, "#bfa77f"),
             ("Sanitizing", "lowers germs on surfaces to safe levels", 18, "#9fc3d6"),
             ("Disinfection", "kills most germs, not all spores", 5, "#7fb59a"),
             ("Sterilization", "destroys all microbial life", 0, "#c9b6e0")]
    o = []
    for i, (name, sub, n, c) in enumerate(steps):
        x = 30 + i * 230; base = 380 - i * 60
        st = D.lin([(0, "#ffffff", None), (1, "#e3dcd1", None)], 0, base - 60, 0, base)
        o.append(f'<path d="M{x},{base} V{base-60} H{x+220} V{base} Z" fill="{st}" stroke="#cfc4b4"/><rect x="{x}" y="{base}" width="220" height="{400-base+20}" fill="#efe9e0" stroke="#cfc4b4"/>')
        # a surface swatch magnified: fewer microbes at each step
        sw = D.lin([(0, "#f7f4ef", None), (1, "#e6e0d6", None)], 0, base - 190, 0, base - 80)
        sx, sy = x + 40, base - 196
        o.append(f'<circle cx="{sx+70}" cy="{sy+60}" r="62" fill="{sw}" stroke="#9aa1a8" stroke-width="4"/>')
        o.append(f'<circle cx="{sx+70}" cy="{sy+60}" r="62" fill="none" stroke="#fff" stroke-width="1.5" opacity=".7"/>')
        cpp = D.clip(ell_d(sx + 70, sy + 60, 60, 60))
        dirt = "".join(f'<circle cx="{sx+20+k*13}" cy="{sy+30+(k%3)*24}" r="{5+(k%2)*3}" fill="#8a6a44" opacity=".55"/>' for k in range(9)) if i == 0 else ""
        o.append(f'<g clip-path="{cpp}">{dirt}{microbes(sx+10, sy+4, 120, 112, n, i)}</g>')
        o.append(f'<path d="M{sx+114},{sy+104} l28,28" stroke="#6b737b" stroke-width="9" stroke-linecap="round"/>')
        reg(name, ell_d(sx + 70, sy + 60, 62, 62))
        o.append(lbl(name, x + 110, base - 50, anchor="middle", size=15, sub=sub))
        if i < 3:
            o.append(path_arrow([(x + 196, base - 84), (x + 236, base - 140)], w=2.5))
    o.append(f'<text x="{W/2}" y="{H-12}" text-anchor="middle" font-size="12" fill="#555">Magnified surfaces: each level removes more. Massage tables and tools are cleaned, then disinfected between clients; sterilization is rarely needed in a massage practice.</text>')
    return svg(W, H, "\n".join(o), "Clean, sanitize, disinfect, sterilize", defs=str(D))


def heart_icon(D, x, y, s=1.0):
    g = D.rad([(0, "#f08a8a", None), (.6, "#c33a3f", None), (1, "#7d1f24", None)], x - 6 * s, y - 6 * s, 24 * s)
    d = f"M{x},{y+18*s} C{x-30*s},{y-2*s} {x-22*s},{y-26*s} {x},{y-12*s} C{x+22*s},{y-26*s} {x+30*s},{y-2*s} {x},{y+18*s} Z"
    return f'<path d="{d}" fill="{g}" stroke="#6e1a22"/>'


def lungs_icon(D, x, y, s=1.0):
    g = D.rad([(0, "#f9d4cf", None), (.7, "#e69b95", None), (1, "#b5655f", None)], x, y, 26 * s)
    o = [f'<path d="M{x-2*s},{y-22*s} V{y-6*s}" stroke="#b5655f" stroke-width="{3*s:.1f}"/>']
    for sg in (-1, 1):
        o.append(f'<path d="{smooth([(x+sg*4*s, y-8*s), (x+sg*20*s, y-14*s), (x+sg*24*s, y+6*s), (x+sg*18*s, y+20*s), (x+sg*6*s, y+16*s)])}" fill="{g}" stroke="#a35a54"/>')
    return "".join(o)


def stomach_icon(D, x, y, s=1.0):
    g = D.rad([(0, "#f5c6b0", None), (.7, "#e19a7c", None), (1, "#b06a4f", None)], x, y, 26 * s)
    return f'<path d="{smooth([(x-6*s, y-22*s), (x+2*s, y-12*s), (x+20*s, y-8*s), (x+22*s, y+10*s), (x+6*s, y+20*s), (x-14*s, y+14*s), (x-12*s, y), (x-10*s, y-16*s)])}" fill="{g}" stroke="#8f553f"/>'


def ben_ans_balance():
    D = Defs("ab")
    W, H = 960, 520
    o = []
    brass = D.lin([(0, "#8a6a2a", None), (.45, "#e8cf7a", None), (.6, "#c9a54a", None), (1, "#7a5a22", None)], 0, 0, 1, 0, user=False)
    brassv = D.lin([(0, "#8a6a2a", None), (.5, "#e8cf7a", None), (1, "#7a5a22", None)], 0, 0, 0, 1, user=False)
    o.append(f'<ellipse cx="480" cy="452" rx="110" ry="16" fill="#000" opacity=".12"/><path d="M400,450 Q480,420 560,450 Z" fill="{brassv}" stroke="#6a4c1a"/>')
    o.append(f'<rect x="472" y="140" width="16" height="300" rx="5" fill="{brass}" stroke="#6a4c1a"/>')
    beam = []
    beam.append(f'<rect x="200" y="140" width="560" height="12" rx="6" fill="{brassv}" stroke="#6a4c1a"/><circle cx="480" cy="146" r="14" fill="{brassv}" stroke="#6a4c1a"/>')
    pans = []
    for sg, cx in ((-1, 220), (1, 740)):
        p_ = [f'<path d="M{cx},152 L{cx-70},270 M{cx},152 L{cx+70},270" stroke="#7a6a50" stroke-width="1.6"/>',
              f'<path d="M{cx-90},270 Q{cx},318 {cx+90},270 Z" fill="{brassv}" stroke="#6a4c1a"/>']
        if sg < 0:
            p_.append(heart_icon(D, cx - 44, 244, 1.1) + lungs_icon(D, cx + 2, 248, 1.0) + stomach_icon(D, cx + 48, 250, .9))
        else:
            p_.append(heart_icon(D, cx - 44, 248, .85) + lungs_icon(D, cx + 2, 250, .85) + stomach_icon(D, cx + 48, 248, 1.1))
        pans.append(f'<g class="ab-p{0 if sg < 0 else 1}">' + "".join(p_) + "</g>")
    o.append(f'<g class="ab-b">{"".join(beam)}{"".join(pans)}</g>')
    o.append(f'<circle cx="480" cy="146" r="5" fill="#5a3f12"/>')
    reg("Sympathetic: fight or flight", rect_d(120, 200, 200, 120))
    reg("Parasympathetic: rest and digest", rect_d(640, 200, 200, 120))
    o.append(lbl("Sympathetic: fight or flight", 220, 344, anchor="middle", size=15))
    o.append(lbl("Parasympathetic: rest and digest", 740, 344, anchor="middle", size=15))
    for k, t in enumerate(("heart rate rises", "breathing speeds up, airways open", "digestion slows")):
        o.append(f'<text x="220" y="{388+k*18}" text-anchor="middle" font-size="12" fill="#444">{t}</text>')
    for k, t in enumerate(("heart rate slows", "breathing slows", "digestion resumes")):
        o.append(f'<text x="740" y="{388+k*18}" text-anchor="middle" font-size="12" fill="#444">{t}</text>')
    o.append(f'<text x="480" y="60" text-anchor="middle" font-size="13" fill="#444">Moderate-pressure massage tips the balance toward rest and digest</text>')
    o.append(path_arrow([(380, 84), (480, 74), (580, 84)], w=3))
    o.append(f'<text x="{W/2}" y="{H-10}" text-anchor="middle" font-size="11" fill="#777">Both divisions of the autonomic nervous system are always active; the balance between them shifts.</text>')
    css = RM % (".ab-b{transform-origin:480px 146px;animation:abb 5s ease-in-out infinite}@keyframes abb{0%,100%{transform:rotate(-6deg)}50%,80%{transform:rotate(6deg)}}"
                ".ab-p0{transform-box:fill-box}.ab-p0,.ab-p1{transform-origin:center top}")
    return svg(W, H, "\n".join(o), "Sympathetic and parasympathetic balance", defs=str(D), css=css)


def rib_cage(D, cx, top, lift=0, s=1.0):
    """Front view of the thorax: ribs (bone), external intercostal fibres, sternum. lift raises the ribs (deg)."""
    o = []
    bone = D.lin([(0, BONE[0], None), (.5, BONE[3], None), (1, BONE[1], None)], 0, 0, 0, 1, user=False)
    for k in range(7):
        y = top + 24 * s + k * 26 * s
        for sg in (-1, 1):
            droop = (30 - lift) * s + k * 2 * s
            w = (70 + k * 10 - max(0, k - 4) * 18) * s
            d = f"M{cx+sg*10*s:.1f},{y:.1f} C{cx+sg*w*.6:.1f},{y-12*s:.1f} {cx+sg*w:.1f},{y+droop*.2:.1f} {cx+sg*(w+8*s):.1f},{y+droop:.1f}"
            o.append(f'<path d="{d}" stroke="{BONE[0]}" stroke-width="{11*s:.1f}" fill="none" stroke-linecap="round"/><path d="{d}" stroke="{BONE[2]}" stroke-width="{8*s:.1f}" fill="none" stroke-linecap="round"/>'
                     f'<path d="{d}" stroke="{BONE[3]}" stroke-width="{2.5*s:.1f}" fill="none" stroke-linecap="round" transform="translate(0,-2)"/>')
            if k < 6:
                for f in range(5):
                    fx = cx + sg * (24 + f * 12 + k * 2) * s
                    o.append(f'<path d="M{fx:.1f},{y+5*s:.1f} l{sg*7*s:.1f},{14*s:.1f}" stroke="{MUSC[1]}" stroke-width="{3*s:.1f}" opacity=".75" class="ic"/>')
    o.append(f'<rect x="{cx-9*s:.1f}" y="{top+10*s:.1f}" width="{18*s:.1f}" height="{170*s:.1f}" rx="{6*s:.1f}" fill="{bone}" stroke="{BONE[0]}"/>')
    return "".join(o)


def ap_breathing():
    D = Defs("br")
    W, H = 960, 520
    o = []
    for i, (title, dome, lift) in enumerate((("Inhale", 330, 14), ("Exhale", 286, 0))):
        x0 = 20 + i * 470; cx = x0 + 220
        cp, fr = panel_frame(D, x0, 16, 440, 420)
        art = [f'<rect x="{x0}" y="16" width="440" height="420" fill="#f6f1ea"/>']
        lg = D.rad([(0, "#f9d4cf", None), (.7, "#e69b95", None), (1, "#c8746f", None)], cx, 200, 170)
        ls = 1.06 if i == 0 else .94
        for sg in (-1, 1):
            lp = [(cx + sg * 16, 80), (cx + sg * 70, 90), (cx + sg * 120 * ls, 180), (cx + sg * 130 * ls, dome - 12), (cx + sg * 30, dome - 30 + (12 if i == 0 else 0))]
            art.append(f'<path d="{smooth(lp)}" fill="{lg}" stroke="#b5655f" stroke-width="1.4"/>')
        art.append(rib_cage(D, cx, 70, lift, 1.0))
        dg = D.lin([(0, MUSC[3], None), (.5, MUSC[2], None), (1, MUSC[0], None)], 0, dome - 60, 0, dome + 30)
        dd = f"M{cx-150},{dome+40} C{cx-140},{dome-40 + (30 if i == 0 else 0)} {cx-40},{dome-60 + (40 if i == 0 else 0)} {cx},{dome-40 + (36 if i == 0 else 0)} C{cx+40},{dome-60 + (40 if i == 0 else 0)} {cx+140},{dome-40 + (30 if i == 0 else 0)} {cx+150},{dome+40} Z"
        art.append(f'<path d="{dd}" fill="{dg}" stroke="{MUSC[0]}" stroke-width="1.4"/>')
        art.append(f'<path d="M{cx-30},{dome-2 + (36 if i == 0 else 0) - 36} q30,-8 60,0" stroke="#f3e6d0" stroke-width="10" fill="none" opacity=".75"/>')
        if i == 0:
            art.append(path_arrow([(cx, dome - 20), (cx, dome + 20)], w=3.5))
            art.append(path_arrow([(cx - 150, 200), (cx - 176, 180)], w=3)); art.append(path_arrow([(cx + 150, 200), (cx + 176, 180)], w=3))
            art.append(f'<text x="{cx}" y="406" text-anchor="middle" font-size="12" fill="#444">diaphragm contracts and flattens; ribs lift; air flows in</text>')
        else:
            art.append(path_arrow([(cx, dome + 10), (cx, dome - 30)], w=3.5))
            art.append(f'<text x="{cx}" y="406" text-anchor="middle" font-size="12" fill="#444">diaphragm relaxes and rises; ribs fall; air flows out (passive at rest)</text>')
        art.append(f'<text x="{x0+20}" y="44" font-size="16" font-weight="700" fill="#333">{title}</text>')
        o.append(fr + f'<g clip-path="{cp}">{"".join(art)}</g>')
        if i == 0:
            reg("Diaphragm", dd); reg("Lungs", rect_d(cx - 130, 84, 260, 120)); reg("External intercostals", rect_d(cx - 140, 96, 70, 150) + " " + rect_d(cx + 70, 96, 70, 150))
            o.append(lbl("Lungs", x0 + 30, 470, px=cx - 96, py=150, plate=False))
            o.append(lbl("External intercostals", x0 + 150, 470, px=cx + 110, py=170))
            o.append(lbl("Diaphragm", x0 + 330, 470, px=cx + 100, py=dome + 10))
    o.append(f'<text x="{W/2}" y="{H-12}" text-anchor="middle" font-size="11" fill="#777">Front view. The diaphragm is the main muscle of breathing; the external intercostals lift the ribs.</text>')
    return svg(W, H, "\n".join(o), "Diaphragm and breathing", defs=str(D))


def path_dvt():
    D = Defs("dv")
    W, H = 960, 520
    o = [f'<rect width="{W}" height="{H}" fill="#f6f1ea"/>']
    # two lower legs seen from behind: left normal, right swollen
    for sg, swell in ((-1, 0), (1, 1)):
        cx = 330 + sg * 90
        kn = (cx, 70); an = (cx + sg * 4, 380)
        wds = [58, 66 + 18 * swell, 70 + 26 * swell, 56 + 16 * swell, 34 + 8 * swell, 26 + 6 * swell]
        pts = [kn, (cx + sg * 2, 120), (cx + sg * 2, 170), (cx + sg * 3, 240), (cx + sg * 4, 320), an]
        o.append(limb(D, pts, wds))
        o.append(foot_back(D, an, 0, 1.4))
        if swell:
            rg = D.rad([(0, "#e0262b", .45), (.6, "#e0262b", .22), (1, "#e0262b", 0)], cx + 6, 190, 70)
            o.append(f'<ellipse class="dv-g" cx="{cx+6}" cy="190" rx="50" ry="90" fill="{rg}"/>')
            for k in range(3):
                o.append(f'<path d="M{cx+58+k*8},{150+k*20} q10,10 0,20 q-10,10 0,20" stroke="#d9772b" stroke-width="2" fill="none" opacity=".8"/>')
    o.append(f'<text x="240" y="460" text-anchor="middle" font-size="12" fill="#555">unaffected leg</text><text x="420" y="460" text-anchor="middle" font-size="12" fill="#555">affected leg</text>')
    # inset: deep vein with a clot
    ix, iy = 740, 210
    vg = D.lin([(0, "#2a4a8a", None), (.5, "#5b7fc4", None), (1, "#24396a", None)], 0, iy - 40, 0, iy + 40)
    o.append(f'<circle cx="{ix}" cy="{iy}" r="130" fill="#f4d9cc" stroke="#fff" stroke-width="6"/>')
    icp = D.clip(ell_d(ix, iy, 128, 128))
    inn = [f'<rect x="{ix-140}" y="{iy-140}" width="280" height="280" fill="#d98d80"/>']
    inn += [f'<path d="M{ix-140},{iy-110+k*12} C{ix-40},{iy-118+k*12} {ix+40},{iy-100+k*12} {ix+140},{iy-112+k*12}" stroke="#a5473f" stroke-width="1" fill="none" opacity=".5"/>' for k in range(20)]
    inn.append(f'<rect x="{ix-140}" y="{iy-34}" width="280" height="68" fill="{vg}" stroke="#1d2f5a"/>')
    cg = D.rad([(0, "#a3343a", None), (.6, "#6e1a22", None), (1, "#3d0c10", None)], ix + 6, iy - 4, 34)
    inn.append(f'<path d="{smooth([(ix-44, iy-6), (ix-20, iy-30), (ix+20, iy-28), (ix+50, iy-10), (ix+44, iy+22), (ix+4, iy+30), (ix-34, iy+20)])}" fill="{cg}" stroke="#2a0709"/>')
    inn.append(f'<path d="M{ix-110},{iy} H{ix-60}" stroke="#fff" stroke-width="3" stroke-dasharray="4 6"/>')
    o.append(f'<g clip-path="{icp}">{"".join(inn)}</g>')
    o.append(f'<path d="M{430},{200} L{ix-128},{iy}" stroke="#888" stroke-width="1.2" stroke-dasharray="4 4"/>')
    reg("Clot in a deep vein", ell_d(ix + 4, iy, 50, 32))
    reg("Swelling", rect_d(370, 110, 110, 200)); reg("Redness or discoloration", ell_d(426, 190, 50, 90))
    reg("Warmth", rect_d(470, 140, 40, 80)); reg("Pain or tenderness", ell_d(426, 200, 36, 50))
    o.append(lbl("Clot in a deep vein", ix, iy + 150, anchor="middle", sub="can break loose and travel to the lungs"))
    o.append(lbl("Swelling", 560, 70, px=470, py=140))
    o.append(lbl("Redness or discoloration", 40, 60, px=410, py=170))
    o.append(lbl("Warmth", 560, 104, px=512, py=170))
    o.append(lbl("Pain or tenderness", 40, 100, px=420, py=220))
    o.append(f'<rect x="40" y="474" width="880" height="34" rx="8" fill="#fbeeee" stroke="#c0392b"/><text x="480" y="496" text-anchor="middle" font-size="14" font-weight="700" fill="#8a1f1f">Signs of a DVT: do not massage the leg. Stop and refer the client for medical care right away.</text>')
    css = RM % ".dv-g{animation:dvg 2.4s ease-in-out infinite}@keyframes dvg{50%{opacity:.55}}"
    return svg(W, H, "\n".join(o), "Deep vein thrombosis warning signs", defs=str(D), css=css)


def bone_fill(D, x0, y0, x1, y1):
    return D.lin([(0, BONE[3], None), (.5, BONE[2], None), (1, BONE[0], None)], x0, y0, x1, y1)


def muscle(D, pts, fib_a, fib_b, n=16):
    d = smooth(pts)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    g = D.lin([(0, MUSC[3], None), (.5, MUSC[2], None), (1, MUSC[0], None)], min(xs), min(ys), max(xs), max(ys))
    cp = D.clip(d)
    (ax, ay), (bx, by) = fib_a, fib_b
    fib = "".join(f'<path d="M{ax:.0f},{ay + k * 7:.0f} L{bx:.0f},{by + k * 7:.0f}" stroke="#5a1318" stroke-width=".8" opacity=".45"/>' for k in range(-n, n))
    return f'<path d="{d}" fill="{g}" stroke="{MUSC[0]}" stroke-width="1.2" opacity=".95"/><g clip-path="{cp}">{fib}</g>'


def kin_rotator_cuff():
    D = Defs("rc")
    W, H = 960, 520
    o = []
    for side in (0, 1):
        x0 = 20 + side * 470
        cp, fr = panel_frame(D, x0, 16, 440, 430)
        T = (lambda P: [(x0 + x, y) for x, y in P]) if side == 0 else (lambda P: [(x0 + 440 - x, y) for x, y in P])
        art = [f'<rect x="{x0}" y="16" width="440" height="430" fill="#f6f1ea"/>']
        hum = T([(318, 150), (350, 134), (382, 150), (390, 190), (378, 230), (372, 420), (344, 420), (340, 230)])
        art.append(f'<path d="{smooth(hum)}" fill="{bone_fill(D, x0+300, 140, x0+400, 400)}" stroke="{BONE[0]}" stroke-width="1.4"/>')
        sc = T([(120, 110), (170, 96), (250, 100), (300, 120), (318, 150), (316, 196), (290, 220), (230, 330), (200, 400), (186, 400), (150, 300), (118, 180)])
        art.append(f'<path d="{smooth(sc)}" fill="{bone_fill(D, x0+120, 100, x0+320, 400)}" stroke="{BONE[0]}" stroke-width="1.4"/>')
        if side == 0:
            art.append(muscle(D, T([(128, 118), (170, 104), (250, 108), (300, 124), (352, 134), (360, 150), (300, 150), (200, 160), (130, 168)]), T([(120, 110)])[0], T([(360, 140)])[0]))
            art.append(muscle(D, T([(126, 192), (220, 170), (300, 160), (370, 170), (372, 192), (320, 212), (250, 290), (204, 320), (150, 290), (128, 230)]), T([(120, 180)])[0], T([(370, 190)])[0]))
            art.append(muscle(D, T([(206, 324), (260, 280), (330, 218), (376, 206), (372, 228), (320, 250), (240, 330), (212, 346)]), T([(200, 330)])[0], T([(376, 216)])[0], 10))
            spine = T([(126, 172), (220, 156), (300, 140), (350, 120), (370, 118)])
            art.append(f'<path d="{smooth(spine, False)}" stroke="{BONE[0]}" stroke-width="14" fill="none" stroke-linecap="round"/><path d="{smooth(spine, False)}" stroke="{BONE[3]}" stroke-width="9" fill="none" stroke-linecap="round"/>')
            art.append(f'<text x="{x0+20}" y="44" font-size="16" font-weight="700" fill="#333">Right shoulder, back view</text>')
            regs = {"Supraspinatus": smooth(T([(128, 118), (250, 108), (360, 150), (200, 160)])), "Infraspinatus": smooth(T([(126, 192), (300, 160), (372, 192), (250, 290), (150, 290)])),
                    "Teres minor": smooth(T([(206, 324), (330, 218), (376, 206), (320, 250), (212, 346)]))}
            for name, (tx, ty), (px, py), sub in (("Supraspinatus", (x0 + 30, 80), T([(230, 128)])[0], "starts abduction (first ~15 degrees)"),
                                                  ("Infraspinatus", (x0 + 30, 400), T([(240, 220)])[0], "lateral (external) rotation"),
                                                  ("Teres minor", (x0 + 250, 400), T([(300, 262)])[0], "lateral (external) rotation")):
                reg(name, regs[name])
                art.append(lbl(name, tx, ty, px=px, py=py, sub=sub, plate=True))
        else:
            art.append(muscle(D, T([(126, 120), (250, 108), (300, 130), (330, 170), (340, 206), (318, 226), (250, 300), (200, 380), (160, 300), (124, 190)]), T([(120, 120)])[0], T([(340, 210)])[0], 22))
            art.append(f'<ellipse cx="{T([(326, 176)])[0][0]}" cy="176" rx="10" ry="30" fill="#4a7fb0" opacity=".3"/>')
            art.append(f'<text x="{x0+20}" y="44" font-size="16" font-weight="700" fill="#333">Right shoulder, front view</text>')
            reg("Subscapularis", smooth(T([(126, 120), (300, 130), (340, 206), (250, 300), (200, 380), (124, 190)])))
            art.append(lbl("Subscapularis", x0 + 30, 400, px=T([(220, 220)])[0][0], py=220, sub="medial (internal) rotation", plate=True))
        o.append(fr + f'<g clip-path="{cp}">{"".join(art)}</g>')
    o.append(f'<text x="{W/2}" y="{H-36}" text-anchor="middle" font-size="12" fill="#555">SITS: supraspinatus, infraspinatus and teres minor attach to the greater tubercle; subscapularis to the lesser tubercle.</text>')
    o.append(f'<text x="{W/2}" y="{H-16}" text-anchor="middle" font-size="12" fill="#555">Together they hold the head of the humerus in the shallow glenoid fossa.</text>')
    return svg(W, H, "\n".join(o), "Rotator cuff (SITS) muscles", defs=str(D))


def kin_joint_types():
    D = Defs("jt")
    W, H = 960, 600
    PW, PH = 296, 220
    o = []
    cart = "#dfeaf3"
    def bone(d, x0, y0, x1, y1):
        return f'<path d="{d}" fill="{bone_fill(D, x0, y0, x1, y1)}" stroke="{BONE[0]}" stroke-width="1.4"/>'
    items = [("Ball-and-socket", "hip, shoulder: all directions"), ("Hinge", "elbow, knee: bend and straighten"), ("Pivot", "atlas on axis, radius on ulna: rotation"),
             ("Saddle", "base of the thumb"), ("Condyloid", "wrist: two directions"), ("Plane (gliding)", "between carpal bones: slides")]
    for i, (name, sub) in enumerate(items):
        x = 18 + (i % 3) * 314; y = 16 + (i // 3) * 290
        cp, fr = panel_frame(D, x, y, PW, PH)
        cx, cy = x + PW / 2, y + PH / 2
        a = [f'<rect x="{x}" y="{y}" width="{PW}" height="{PH}" fill="#f6f1ea"/>']
        cls = f"jt{i}"
        if i == 0:
            a.append(bone(f"M{cx-120},{cy-90} C{cx-40},{cy-100} {cx+10},{cy-70} {cx+40},{cy-50} C{cx+10},{cy-20} {cx-10},{cy+10} {cx-30},{cy+20} C{cx-60},{cy+10} {cx-110},{cy-20} {cx-120},{cy-90} Z", cx - 120, cy - 100, cx + 40, cy + 20))
            a.append(f'<g class="{cls}">' + bone(f"M{cx-12},{cy-36} a34,34 0 1,1 30,52 L{cx+70},{cy+90} L{cx+40},{cy+104} L{cx-4},{cy+30} Z", cx - 20, cy - 40, cx + 70, cy + 100) + f'<circle cx="{cx+2}" cy="{cy-4}" r="34" fill="{cart}" opacity=".35"/></g>')
            a.append(arc_arrow(cx + 2, cy - 4, 62, 20, 300, ry=46))
        elif i == 1:
            a.append(bone(f"M{cx-130},{cy-50} L{cx-10},{cy-36} a26,26 0 1,1 0,52 L{cx-130},{cy+6} Z", cx - 130, cy - 50, cx + 20, cy + 16))
            a.append(f'<g class="{cls}">' + bone(f"M{cx+4},{cy-30} a30,30 0 0,1 10,56 L{cx+130},{cy+40} L{cx+130},{cy+64} L{cx+4},{cy+30} Z", cx, cy - 30, cx + 130, cy + 64) + "</g>")
            a.append(arc_arrow(cx + 10, cy - 10, 90, 20, -50))
        elif i == 2:
            a.append(f'<ellipse cx="{cx}" cy="{cy+20}" rx="110" ry="46" fill="{bone_fill(D, cx-110, cy-26, cx+110, cy+66)}" stroke="{BONE[0]}" stroke-width="1.4"/>')
            a.append(f'<ellipse cx="{cx}" cy="{cy+20}" rx="70" ry="26" fill="#e9dcc4" stroke="{BONE[0]}"/>')
            a.append(f'<g class="{cls}"><rect x="{cx-12}" y="{cy-70}" width="24" height="90" rx="10" fill="{bone_fill(D, cx-12, cy-70, cx+12, cy+20)}" stroke="{BONE[0]}"/><ellipse cx="{cx}" cy="{cy+20}" rx="14" ry="8" fill="{BONE[1]}"/></g>')
            a.append(f'<path d="M{cx+18},{cy+20} q40,8 54,0" stroke="#7a6a50" stroke-width="5" fill="none" opacity=".4"/>')
            a.append(arc_arrow(cx, cy - 50, 44, 200, 340, ry=14))
        elif i == 3:
            a.append(bone(f"M{cx-110},{cy+90} L{cx-60},{cy+10} C{cx-30},{cy-10} {cx+30},{cy-10} {cx+60},{cy+10} L{cx+110},{cy+90} Z", cx - 110, cy - 10, cx + 110, cy + 90))
            a.append(f'<g class="{cls}">' + bone(f"M{cx-60},{cy-6} C{cx-30},{cy+14} {cx+30},{cy+14} {cx+60},{cy-6} L{cx+40},{cy-100} L{cx-40},{cy-100} Z", cx - 60, cy - 100, cx + 60, cy + 14) + "</g>")
            a.append(path_arrow([(cx - 90, cy - 30), (cx - 120, cy - 30)], w=3)); a.append(path_arrow([(cx + 90, cy - 30), (cx + 120, cy - 30)], w=3))
            a.append(path_arrow([(cx + 70, cy - 60), (cx + 70, cy - 90)], w=3)); a.append(path_arrow([(cx + 70, cy + 0), (cx + 70, cy + 30)], w=3))
        elif i == 4:
            a.append(bone(f"M{cx-120},{cy+90} L{cx-120},{cy+20} C{cx-60},{cy-10} {cx+60},{cy-10} {cx+120},{cy+20} L{cx+120},{cy+90} Z", cx - 120, cy - 10, cx + 120, cy + 90))
            a.append(f'<g class="{cls}">' + bone(f"M{cx-80},{cy-90} L{cx-80},{cy-20} C{cx-50},{cy+14} {cx+50},{cy+14} {cx+80},{cy-20} L{cx+80},{cy-90} Z", cx - 80, cy - 90, cx + 80, cy + 14) + "</g>")
            a.append(arc_arrow(cx, cy, 104, 210, 330, ry=40))
            a.append(path_arrow([(cx + 110, cy - 50), (cx + 110, cy - 80)], w=3))
        else:
            a.append(bone(f"M{cx-110},{cy+10} h220 v70 h-220 Z", cx - 110, cy + 10, cx + 110, cy + 80))
            a.append(f'<g class="{cls}">' + bone(f"M{cx-80},{cy-60} h160 v68 h-160 Z", cx - 80, cy - 60, cx + 80, cy + 8) + "</g>")
            a.append(path_arrow([(cx - 30, cy - 76), (cx + 40, cy - 76)], w=3))
        o.append(fr + f'<g clip-path="{cp}">{"".join(a)}</g>')
        reg(name, rect_d(x, y, PW, PH))
        o.append(lbl(name, cx, y + PH + 6, anchor="middle", size=15, sub=sub))
    css = RM % (".jt0{transform-origin:" + f"{18+148}px {16+106}px" + ";animation:jtb 4s ease-in-out infinite}@keyframes jtb{25%{transform:rotate(18deg)}75%{transform:rotate(-14deg)}}"
                ".jt1{transform-origin:" + f"{332+158}px {16+110}px" + ";animation:jth 3s ease-in-out infinite}@keyframes jth{50%{transform:rotate(-40deg)}}"
                ".jt2{transform-box:fill-box;transform-origin:center;animation:jtp 3s ease-in-out infinite}@keyframes jtp{50%{transform:scaleX(-1)}}"
                ".jt5{animation:jtg 2.4s ease-in-out infinite alternate}@keyframes jtg{to{transform:translateX(18px)}}")
    return svg(W, H, "\n".join(o), "Synovial joint types in motion", defs=str(D), css=css)


def eth_boundary_types():
    D = Defs("bt")
    W, H = 960, 580
    PW, PH = 296, 190
    o = []
    items = [("Physical", "touch, draping and personal space, with consent"), ("Emotional", "listen with care; don't counsel or overshare"),
             ("Sexual", "never, in any form, with a client"), ("Financial", "fees set in advance; no gifts or deals that influence care"),
             ("Informational", "keep records and conversations confidential")]
    pos = [(18, 16), (332, 16), (646, 16), (175, 300), (489, 300)]
    for i, ((name, sub), (x, y)) in enumerate(zip(items, pos)):
        cp, fr = panel_frame(D, x, y, PW, PH)
        a = [room(D, PW, y + PH, y + PH - 30, x, y) if i in (1, 3, 4) else f'<rect x="{x}" y="{y}" width="{PW}" height="{PH}" fill="#f3ede5"/>' + table_top(x + 6, y + 12, PW - 12, PH - 24)]
        cx = x + PW / 2
        if i == 0:
            back, lm = prone_back(D, x + 40, y + 100, .5)
            a.append(back)
            a.append(hand(D, (lm["mid"][0] - 10, lm["mid"][1] + 40), ang=-20, s=.6, view="dorsal"))
        elif i == 1:
            a.append(f'<g transform="translate({2*(x+200)},0) scale(-1,1)">' + side_bust(D, (x + 200, y + 110), .55, hair="#7b4b2a", long_hair=True) + "</g>")
            a.append(side_bust(D, (x + 96, y + 110), .55, tone=SKIN2, shirt=PANTS, hair="#211a16"))
            a.append(bubble(x + 150, y + 14, 120, 34, (x + 190, y + 66)) + f'<path d="M{x+162},{y+28} h96 M{x+162},{y+38} h70" stroke="#9aa1a8" stroke-width="1.6"/>')
        elif i == 2:
            back, lm = prone_back(D, x + 30, y + 96, .5)
            a.append(back)
            a.append(f'<path d="M{x+150},{y+60} q10,40 0,80" stroke="#7f97ad" stroke-width="4" fill="none" stroke-dasharray="2 4"/><circle cx="{x+250}" cy="{y+40}" r="18" fill="#fff" stroke="#c0392b" stroke-width="3"/><path d="M{x+237},{y+53} L{x+263},{y+27}" stroke="#c0392b" stroke-width="3"/>')
        elif i == 3:
            a.append(f'<rect x="{x+40}" y="{y+20}" width="120" height="100" rx="4" fill="#5c4632"/><rect x="{x+46}" y="{y+26}" width="108" height="88" fill="#fffdf8"/><text x="{x+100}" y="{y+44}" text-anchor="middle" font-size="11" font-weight="700" fill="#333">Session fees</text>'
                     + "".join(f'<path d="M{x+56},{y+60+k*14} h60 M{x+126},{y+60+k*14} h20" stroke="#9aa1a8" stroke-width="1.5"/>' for k in range(4)))
            a.append(f'<rect x="{x+190}" y="{y+90}" width="40" height="56" rx="6" fill="#3a3f45"/><rect x="{x+196}" y="{y+96}" width="28" height="14" rx="2" fill="#9fd3c7"/>' + "".join(f'<rect x="{x+198+(k%3)*9}" y="{y+116+(k//3)*9}" width="6" height="5" rx="1" fill="#8d959d"/>' for k in range(9)))
        else:
            a.append(cabinet(D, cx - 50, y + 26, 100, 130))
        o.append(fr + f'<g clip-path="{cp}">{"".join(a)}</g>')
        reg(name, rect_d(x, y, PW, PH))
        o.append(lbl(name, cx, y + PH + 6, anchor="middle", size=15, sub=sub))
    o.append(f'<text x="{W/2}" y="{H-12}" text-anchor="middle" font-size="12" fill="#555">The therapist holds more power in the relationship, so keeping every boundary is the therapist\'s job.</text>')
    return svg(W, H, "\n".join(o), "Types of professional boundaries", defs=str(D))


BUILD = {"ben-strokes": ben_strokes, "kin-movements": kin_movements, "kin-planes-motion": kin_planes_motion, "eth-transference": eth_transference, "eth-scope-flow": eth_scope_flow, "eth-confidentiality": eth_confidentiality, "path-endangerment": path_endangerment, "ap-directional": ap_directional, "prac-hand-hygiene": prac_hand_hygiene, "ben-lymph-flow": ben_lymph_flow, "ap-heart-flow": ap_heart_flow, "kin-contraction-types": kin_contraction_types, "asmt-pitting-edema": asmt_pitting_edema, "prac-infection-ladder": prac_infection_ladder, "ben-ans-balance": ben_ans_balance, "ap-breathing": ap_breathing, "path-dvt": path_dvt, "kin-rotator-cuff": kin_rotator_cuff, "kin-joint-types": kin_joint_types, "eth-boundary-types": eth_boundary_types}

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
