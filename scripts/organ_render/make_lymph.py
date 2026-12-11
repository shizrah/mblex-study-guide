from compose import *; from paths import smooth
exec(open('lymph.py').read().replace("save(V)",""))
import json
D=Diagram('ben-lymph-flow',960,720,'Superficial lymph flow toward the terminus'); D.views=[]
info=json.load(open('out/lymph-skin-info.json')); ar=info['H']/info['W']; h=680; w=h/ar
P=D.place(['lymph-skin','lymph-top'],480-w/2,16,w,'lymph-body',bg=(255,255,255,255))
def c3(ns): return np.concatenate([verts(n) for n in ns]).mean(0)
def side(ns,s): return [n for n in ns if n.endswith('.'+s)]
ijl=verts('Internal jugular vein.l'); angL=ijl[np.argmin(ijl[:,2])]; ijr=verts('Internal jugular vein.r'); angR=ijr[np.argmin(ijr[:,2])]
def circ(pt,r=10):
    c=project(info,pt); return [[c[0]+r*np.cos(t),c[1]+r*np.sin(t)] for t in np.linspace(0,2*np.pi,12,endpoint=False)]
D.label(P,'Cervical nodes',CERV,1,'L',sub='neck',minarea=1,pt3=c3(side(CERV,'r')))
D.label(P,'Axillary nodes',AXIL,1,'R',sub='armpit',minarea=1,pt3=c3(side(AXIL,'l')))
D.label(P,'Inguinal nodes',ING,1,'L',sub='groin',minarea=1,pt3=c3(side(ING,'r')))
D.label(P,'Terminus (venous angles)',side='R',sub='lymph returns to the blood here',pt3=angL,polys=[circ(angL),circ(angR)])
D.layout(480-w/2-20,480+w/2+20,60,600,gap=60)
# halos around node groups
for grp in (side(CERV,'r'),side(CERV,'l'),side(AXIL,'r'),side(AXIL,'l'),side(ING,'r'),side(ING,'l')):
    if not grp: continue
    V3=np.concatenate([verts(n) for n in grp]); pts=np.array([D.p3(P,p,1) for p in V3[::20]])
    cx,cy=np.median(pts,0); rx=min(20,max(9,(np.percentile(pts[:,0],85)-np.percentile(pts[:,0],15))/2+6)); ry=min(24,max(9,(np.percentile(pts[:,1],85)-np.percentile(pts[:,1],15))/2+6))
    D.extra_back.append('')
    D.extra.insert(0,f'<ellipse class="halo" cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}"/>')
D.css.append('.halo{fill:#2f9a5c;fill-opacity:.16;stroke:#2f9a5c;stroke-opacity:.5;stroke-width:1}.lf{fill:none;stroke:#1f7a45;stroke-width:3;stroke-linecap:round;stroke-dasharray:2 8}@media (prefers-reduced-motion:no-preference){.lf{animation:lff 1.8s linear infinite}@keyframes lff{to{stroke-dashoffset:-20}}}')
D.defs.append('<marker id="lah" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="#1f7a45"/></marker>')
def sk(n): return verts(n).mean(0)
def arrow(pts3):
    d=smooth([D.p3(P,p,0) for p in pts3]); D.extra.append(f'<path class="lf" d="{d}" marker-end="url(#lah)"/>')
for s in 'rl':
    ax=c3(side(AXIL,s)); ing=c3(side(ING,s)); cv=c3(side(CERV,s))
    arrow([sk(f'Palm.{s}'),sk(f'Anterior region of forearm.{s}') if f'Anterior region of forearm.{s}' in BY else sk(f'Palm.{s}'),sk(f'Anterior region of arm.{s}'),ax])
    arrow([sk(f'Anterior region of leg.{s}'),sk(f'Anterior region of knee.{s}'),sk(f'Anterior region of thigh.{s}'),ing])
    arrow([sk(f'Parotideomasseteric region.{s}') if f'Parotideomasseteric region.{s}' in BY else cv+[0,0,60],cv])
    arrow([sk(f'Pectoral region.{s}')+[0,0,-60],ax+[ (30 if s=='l' else -30),0,-10]])
    arrow([ing+[(-40 if s=='l' else 40),0,120],ing+[0,0,25]])
    arrow([ax+[(-15 if s=='l' else 15),0,20], (angL if s=='l' else angR)+[(20 if s=='l' else -20),-10,-5]])
D.caps.append((480,700,'Superficial lymph moves one way: from the limbs and trunk toward node groups, then on to the venous angles at the base of the neck. Nodes are drawn true to size.','cap','middle'))
D.write(); print('ok')
