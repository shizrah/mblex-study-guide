from compose import *
exec(open('plumb.py').read().replace("save(V)",""))
import json
info=json.load(open('out/plumb-info.json'))
tib=verts('Tibia.r'); kn=np.r_[fem[fem[:,2]<fem[:,2].min()+15],tib[tib[:,2]>tib[:,2].max()-15]].mean(0)
LM['knee']=pose_pt(kn,'leg')
D=Diagram('asmt-plumb',960,700,'Plumb line: ideal standing posture from the side'); D.views=[]
ar=info['H']/info['W']; h=640; w=h/ar
P=D.place(['plumb'],390,20,w,'plumb-side',bg=(255,255,255,255))
def circ(pt,r=9):
    c=project(info,pt); return [[c[0]+r*np.cos(t),c[1]+r*np.sin(t)] for t in np.linspace(0,2*np.pi,12,endpoint=False)]
def online(z): return [LM['ank'][0],L,z]
D.label(P,'Earlobe',side='R',pt3=LM['ear'],polys=[circ(LM['ear'])])
D.label(P,'Shoulder joint',side='R',pt3=LM['sh'],polys=[circ(LM['sh'],12)])
D.label(P,'Greater trochanter',side='R',pt3=LM['gt'],polys=[circ(LM['gt'],12)])
D.label(P,'Slightly in front of the knee joint',side='R',pt3=online(LM['knee'][2]),polys=[circ(online(LM['knee'][2]),12)])
D.label(P,'Slightly in front of the lateral malleolus',side='R',pt3=online(LM['ank'][2]),polys=[circ(online(LM['ank'][2]),12)])
D.layout(0,615,40,630,gap=40)
top=D.p3(P,[0,L,1800]); bot=D.p3(P,[0,L,-5])
D.extra.append(f'<path d="M{top[0]:.0f},{top[1]:.0f} L{bot[0]:.0f},{bot[1]-14:.0f}" stroke="#2b5fb3" stroke-width="2" stroke-dasharray="7 5"/><path d="M{bot[0]-7:.0f},{bot[1]-16:.0f} L{bot[0]+7:.0f},{bot[1]-16:.0f} L{bot[0]:.0f},{bot[1]:.0f} Z" fill="#2b5fb3"/>')
for t,y in (('A plumb line hangs straight down',80),('beside the client, who stands',100),('relaxed and barefoot. In ideal',120),('posture it passes through or near',140),('these landmarks.',160)):
    D.caps.append((40,y,t,'cap','start'))
for t,y in (('Use it to notice deviations (for',220),('example a forward head or a',240),('swayback), not to diagnose.',260)):
    D.caps.append((40,y,t,'cap','start'))
D.caps.append((40,600,'Right side view; skin shown see-through over the skeleton.','cap','start'))
D.write(); print('ok')
