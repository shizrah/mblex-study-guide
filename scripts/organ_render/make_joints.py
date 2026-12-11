from compose import *
exec(open('joints2.py').read().split("V=[]")[0])
import json
D=Diagram('kin-joint-types',960,720,'Six types of synovial joint'); D.views=[]
meta=[('ball','Ball-and-socket','hip, shoulder: all directions',fem_c,'mono'),('hinge','Hinge','elbow: bend and straighten',elb_c,'mono'),('pivot','Pivot','atlas on axis: rotation (turning the head)',dens,'sym'),
      ('saddle','Saddle','base of the thumb',cmc,'sym'),('condyloid','Condyloid','wrist: two directions, no rotation',rc,'sym'),('plane','Plane (gliding)','between carpal bones: small slides',verts('Capitate bone.r').mean(0),None)]
D.css.append('.card{fill:#f6f1e9;stroke:#e2d9cc}.jf1,.jf2{opacity:0}@media (prefers-reduced-motion:no-preference){.m1{animation:m1 6s ease-in-out infinite}.m2{animation:m2 6s ease-in-out infinite}.s1{animation:s1 6s ease-in-out infinite}.s2{animation:s2 6s ease-in-out infinite}@keyframes m1{0%,100%{opacity:0}25%,75%{opacity:1}}@keyframes m2{0%,30%,70%,100%{opacity:0}50%{opacity:1}}@keyframes s1{0%,50%,100%{opacity:0}25%{opacity:1}}@keyframes s2{0%,50%,100%{opacity:0}75%{opacity:1}}}')
for i,(k,name,sub,piv,mode) in enumerate(meta):
    cx=20+i%3*313; cy=14+i//3*350; cw=294; ch=330
    D.extra_back.append(f'<rect class="card" x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="12"/>')
    info=json.load(open(f'out/jt-{k}-0-info.json')); ar=info['H']/info['W']
    mw,mh=270,238; w=min(mw,mh/ar); h=w*ar; x=cx+(cw-w)/2; y=cy+12+(mh-h)/2
    P0=D.place([f'jt-{k}-0'],x,y,w,f'joint-{k}',bg=None)
    if mode:
        for f in (1,2):
            D.place([f'jt-{k}-{f}'],x,y,w,f'joint-{k}-{f}',bg=None,frame_class=f'jf{f} {"m" if mode=="mono" else "s"}{f}')
    mov=J[k]['mov']
    D.label(P0,name,mov,0,'C',sub=sub,pt3=piv,pos=(cx+cw/2,cy+262))
D.caps.append((480,712,'3D bones; the moving bone is tinted gold and loops through its movement. Plane joint: the bones only slide a little.','cap','middle'))
D.write(); print('ok')
