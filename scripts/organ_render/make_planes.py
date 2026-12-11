from compose import *
exec(open('planes2.py').read().replace("save(V)",""))
import json
D=Diagram('kin-planes',960,700,'Body planes and the movements in each'); D.views=[]
info=json.load(open('out/planes-info.json')); ar=info['H']/info['W']
h=660; w=h/ar
P=D.place(['planes'],170,14,w,'body-planes',bg=(255,255,255,255))
def corners(pl):
    n=np.array(pl['n'],float); u=np.array(pl['u'],float); v=np.cross(n,u); p=np.array(pl['p'])
    return [project(info,p+a*u*pl['w']/2+b*v*pl['h']/2) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
sag,fro,tra=PL
D.label(P,'Sagittal plane: left and right',side='R',sub='Movements: flexion and extension',pt3=[0,-10,1500],polys=[corners(sag)])
D.label(P,'Frontal (coronal) plane: front and back',side='R',sub='Movements: abduction, adduction, lateral flexion',pt3=[300,-10,1250],polys=[corners(fro)])
D.label(P,'Transverse plane: upper and lower',side='R',sub='Movements: rotation (medial and lateral)',pt3=[330,-10,1010],polys=[corners(tra)])
D.layout(0,560,140,420,gap=80)
for i,t in enumerate(['Midsagittal (median) plane = equal left and right halves.','Parasagittal plane = unequal halves.','Transverse sections are cross sections.','Figure in anatomical position: standing, facing','forward, arms at the sides, palms forward.']):
    D.caps.append((560,520+i*20,t,'cap','start'))
D.write(); print('ok')
