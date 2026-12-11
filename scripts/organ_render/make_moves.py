from compose import *
exec(open('moves2.py').read().split("V=[]\nfor k")[0])
import json
D=Diagram('kin-movements',960,720,'Movements at joints'); D.views=[]
D.css.append('.card{fill:#f6f1e9;stroke:#e2d9cc}.vw{fill:#777}.f1,.f2,.f3{opacity:0}@media (prefers-reduced-motion:no-preference){.mono1{animation:m1 6s ease-in-out infinite}.mono2{animation:m2 6s ease-in-out infinite}.sym1{animation:s1 6s ease-in-out infinite}.sym2{animation:s2 6s ease-in-out infinite}.circ1{animation:c1 6s linear infinite}.circ2{animation:c2 6s linear infinite}.circ3{animation:c3 6s linear infinite}@keyframes m1{0%,100%{opacity:0}25%,75%{opacity:1}}@keyframes m2{0%,30%,70%,100%{opacity:0}50%{opacity:1}}@keyframes s1{0%,50%,100%{opacity:0}25%{opacity:1}}@keyframes s2{0%,50%,100%{opacity:0}75%{opacity:1}}@keyframes c1{0%,15%,45%,100%{opacity:0}25%,35%{opacity:1}}@keyframes c2{0%,40%,70%,100%{opacity:0}50%,60%{opacity:1}}@keyframes c3{0%,65%,95%,100%{opacity:0}75%,85%{opacity:1}}}')
for i,(k,m) in enumerate(M.items()):
    cx=12+i%4*236; cy=10+i//4*352; cw=226; ch=340
    D.extra_back.append(f'<rect class="card" x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="12"/>')
    D.caps.append((cx+cw/2,cy+18,m['view'],'cap vw','middle'))
    info=json.load(open(f'out/mv-{k}-0-info.json')); ar=info['H']/info['W']
    mw,mh=206,236; w=min(mw,mh/ar); h=w*ar; x=cx+(cw-w)/2; y=cy+26+(mh-h)/2
    P0=D.place([f'mv-{k}-0'],x,y,w,f'move-{k}',bg=None)
    for f in range(1,len(m['frames'])):
        D.place([f'mv-{k}-{f}'],x,y,w,f'move-{k}-{f}',bg=None,frame_class=f'f{f} {m["mode"]}{f}')
    names=[n for gk,ns in (m['mov'].items() if m['mov']!='spine' else [('s',SPINE)]) for n in ns]
    D.label(P0,m['lbl'],names,0,'C',sub=m['sub'],pos=(cx+cw/2,cy+272),anchor=('svg',(cx+cw/2,cy+262)))
    D.labels[-1]['lead']=False
D.caps.append((480,712,'3D bones; the moving part is tinted gold and loops through the movement in both directions.','cap','middle'))
D.write(); print('ok')
