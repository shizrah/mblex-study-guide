from compose import *; from paths import smooth
exec(open('organs.py').read().replace("save(V)",""))
import json
D=Diagram('ap-organs',960,740,'Major organs of the chest and abdomen'); D.views=[]
info=json.load(open('out/org-front-info.json')); ar=info['H']/info['W']; w=285; h=w*ar
PA=D.place(['org-front'],197,30,w,'organs-front',bg=(255,255,255,255))
PB=D.place(['org-deep'],487,30,w,'organs-deep',bg=(255,255,255,255))
D.caps+=[(340,22,'Front view','ttl','middle'),(630,22,'Behind the intestines','ttl','middle')]
D.label(PA,'Lungs',LUNGS,0,'L',ay=0.3)
D.label(PA,'Heart',['Right ventricle','Left ventricle','Right atrium'],0,'L')
D.label(PA,'Liver',['Liver'],0,'L',sub='right upper abdomen')
D.label(PA,'Gallbladder',['Gallbladder'],0,'L',minarea=4)
D.label(PA,'Stomach',['Stomach'],0,'L',sub='left upper abdomen',ay=0.85)
D.label(PA,'Small intestine',SI,0,'L')
D.label(PA,'Large intestine (colon)',COLON,0,'L',ay=0.7)
D.label(PB,'Spleen',['Spleen'],0,'R')
D.label(PB,'Adrenal glands',['Suprarenal gland.l','Suprarenal gland.r'],0,'R',minarea=4)
D.label(PB,'Pancreas',['Pancreas'],0,'R')
D.label(PB,'Kidneys',['Kidney.l','Kidney.r'],0,'R',sub='behind the gut',ay=0.5)
D.label(PB,'Ureters',['Ureter.l','Ureter.r'],0,'R',minarea=4,ay=0.75)
D.label(PB,'Urinary bladder',['Urinary bladder'],0,'R')
D.layout(185,785,60,650,gap=48)
D.defs.append('<marker id="cah" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="#7a3d12"/></marker>')
D.css.append('.cf{fill:none;stroke:#7a3d12;stroke-width:3.5;stroke-linecap:round;stroke-dasharray:2 9}.cfh{fill:none;stroke:#fff;stroke-width:7;stroke-linecap:round;opacity:.6}@media (prefers-reduced-motion:no-preference){.cf{animation:cff 1.8s linear infinite}@keyframes cff{to{stroke-dashoffset:-22}}}')
def m(ns): 
    mk=D.mask(PA,ns,0); ys,xs=np.nonzero(mk); return xs,ys
xa,ya=m(['Ascending colon']); xt,yt=m(['Transverse colon']); xd,yd=m(['Descending colon'])
pts=[(np.median(xa),np.percentile(ya,85)),(np.median(xa),np.percentile(ya,20)),(np.percentile(xt,15),np.median(yt)),(np.percentile(xt,85),np.median(yt)),(np.median(xd),np.percentile(yd,20)),(np.median(xd),np.percentile(yd,85))]
d=smooth([D.px(PA,p) for p in pts]); D.extra.append(f'<path class="cfh" d="{d}"/><path class="cf" d="{d}" marker-end="url(#cah)"/>')
D.caps.append((480,712,'Arrows: the colon carries waste up the right side, across, and down the left, which is why abdominal massage follows it clockwise.','cap','middle'))
D.caps.append((480,730,'3D organs with the skeleton faded. In the right panel the liver, stomach and intestines are removed to show the organs behind them.','cap','middle'))
D.write(); print('ok')
