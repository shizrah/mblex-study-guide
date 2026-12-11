import sys; sys.argv=['x']
exec(open('hl.py').read().split("import json as J")[0].replace("save(V)",""))
from compose import *; from paths import smooth
import json
views=json.load(open('views.json'))
D=Diagram('ap-heart-flow',960,640,'Blood flow through the heart'); D.views=views
P=D.place(['hl-lung','hl-heart'],215,28,530,'heart-lungs',bg=(255,255,255,255))
c3=lambda ns: ctr(ns)[0]
D.label(P,'Vena cavae',VC,1,'L',sub='from the body (low-oxygen)')
D.label(P,'Right atrium',['Right atrium'],1,'L')
D.label(P,'Right ventricle',['Right ventricle'],1,'L',ay=0.6)
D.label(P,'Lungs',LUNGS,0,'L',sub='blood picks up oxygen',ay=0.75)
D.label(P,'Pulmonary artery',PA,1,'R',sub='to the lungs')
D.label(P,'Pulmonary veins',PV+PVB,0,'R',sub='from the lungs (oxygen-rich)')
D.label(P,'Left atrium',['Left atrium'],1,'R')
D.label(P,'Left ventricle',['Left ventricle'],1,'R',ay=0.6)
D.label(P,'Aorta',['Ascending aorta','Aortic arch'],1,'R',sub='to the body')
D.layout(195,765,40,560,gap=40)
def pth(ns3): return smooth([D.p3(P,p,1) for p in ns3])
svc_top=c3(['Superior vena cava'])+[0,0,22]; ivc_bot=c3(['Inferior vena cava (thoracic part)'])-[0,0,30]
ra=c3(['Right atrium']); rv=c3(['Right ventricle']); pt=c3(['Pulmonary trunk']); bif=c3(['Bifurcation of pulmonary trunk'])
lpa=c3(['Left pulmonary artery']); rpa=c3(['Right pulmonary artery'])
la=c3(['Left atrium']); lv=c3(['Left ventricle']); asc=c3(['Ascending aorta']); arch=c3(['Aortic arch']); tho=c3(['Thoracic aorta'])
lspv=c3(['Left superior pulmonary vein']); rspv=c3(['Right superior pulmonary vein'])
lfar=lpa+[45,0,-10]; rfar=rpa+[-70,0,-10]
def seg(pts,cls): 
    d=pth(pts); D.extra.append(f'<path class="fh" d="{d}"/><path class="fl {cls}" d="{d}" marker-end="url(#ah{cls[-1]})"/>')
D.defs.append('<marker id="ahb" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="#1d3f8f"/></marker><marker id="ahr" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="#b0121b"/></marker>')
D.css.append('.fl{fill:none;stroke-width:4;stroke-linecap:round;stroke-dasharray:2 9}.fb{stroke:#1d3f8f}.fr{stroke:#b0121b}.fh{fill:none;stroke:#fff;stroke-width:7;stroke-linecap:round;opacity:.6}@media (prefers-reduced-motion:no-preference){.fl{animation:hff 1.6s linear infinite}@keyframes hff{to{stroke-dashoffset:-22}}}')
def sg(pts,cls):
    d=smooth(pts); D.extra.append(f'<path class="fh" d="{d}"/><path class="fl {cls}" d="{d}" marker-end="url(#ah{cls[-1]})"/>')
for p in ([(447,140),(447,205)],[(460,535),(460,425)],[(438,300),(468,342),(508,352)],[(545,335),(543,272),(536,222)],[(548,205),(595,228),(632,292)],[(518,200),(470,214),(412,228),(345,242)]): sg(p,'fb')
for p in ([(712,305),(650,272),(604,252)],[(300,282),(358,258),(398,238)],[(588,268),(606,300),(612,332)],[(487,236),(487,180),(508,128),(532,140)],[(500,445),(500,505)]): sg(p,'fr')
D.caps.append((480,598,'Body → vena cavae → right atrium → right ventricle → pulmonary artery → lungs → pulmonary veins → left atrium → left ventricle → aorta → body','cap','middle'))
D.caps.append((480,618,'Front view. Blue = low-oxygen blood, red = oxygen-rich blood. The left atrium sits at the back of the heart; only its ear-shaped auricle shows from the front.','cap','middle'))
D.write()
print('ok')
