exec(open('body.py').read())
exec(open('joints2.py').read().split("HAND=")[0].split("exec(")[0]) if False else None
from scipy.spatial import cKDTree
def rotm(axis,deg):
    k=np.array(axis,float); k/=np.linalg.norm(k); th=np.radians(deg)
    K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(th)*K+(1-np.cos(th))*K@K
SKN=[n for n in SKIN if 'Urogenital' not in n and 'Hair' not in n and 'hair' not in n]
BON=[n for n in BONES_ALL if 'Hyoid' not in n]
cent={n:verts(n).mean(0) for n in SKN+BON}
fib=verts('Fibula.r'); ank=fib[fib[:,2]<fib[:,2].min()+25].mean(0)
fem=verts('Femur.r'); prox=fem[fem[:,2]>fem[:,2].max()-80]; gt=prox[np.argmin(prox[:,0])]
hipc=np.array([-84.1,4.7,860.0])
c7=verts('Vertebra C7').mean(0)
lob=verts('Lobule of auricle.r').mean(0); hum=verts('Humerus.r'); hh=hum[hum[:,2]>hum[:,2].max()-40].mean(0)
L=ank[1]-10
# solve t1 (ankle), t2 (hip), t3 (neck) as small angle rotations about x axis; y shift = dz * tan(t)
import math
t1=math.atan((L-gt[1])/(gt[2]-ank[2]))
def after1(p): return p[1]+(p[2]-ank[2])*math.tan(t1)
t2=math.atan((L-after1(hh))/(hh[2]-hipc[2]))
def after2(p): return after1(p)+(p[2]-hipc[2])*math.tan(t2)
t3=math.atan((L-after2(lob))/(lob[2]-c7[2]))
print('deg',[round(math.degrees(t),2) for t in (t1,t2,t3)])
# rotation about +x by angle a: y'=y cos - z sin.. we want +dy for +dz => rotate by -a
chain_all=[dict(p=ank.tolist(),a=[1,0,0],deg=-math.degrees(t1))]
def grp(n):
    c=cent[n]
    if c[2]>c7[2]-5 and abs(c[0])<120: return 'head'
    if c[2]>hipc[2]+40: return 'trunk'
    return 'leg'
P={'leg':chain_all,'trunk':[dict(p=hipc.tolist(),a=[1,0,0],deg=-math.degrees(t2))]+chain_all}
dy=L-after2(lob)
P['head']=[dict(p=[0,0,0],a=[1,0,0],deg=0,t=[0,float(dy),0])]+P['trunk']
print('head shift',dy)
# note: chain applies first..last: local rotations first then parent: our poseMatrix premultiplies in order, so list child-first
items=[dict(n=n,c=0xe9e1d0,r=0.55,p=grp(n)) for n in BON]+[dict(n=n,c=0xdca783,r=0.7,o=0.3,p=grp(n)) for n in SKN]
for k,x in enumerate(items): x['id']=k+1
V=[dict(id='plumb',dir=[1,0,0],up=[0,0,1],width=520,items=items,poses=P,pad=0.05,ao=8)]
save(V)
def pose_pt(p,g):
    p=np.array(p,float)
    for s in P[g]:
        if s.get('t'): p=p+np.array(s['t'])
        else: p=(p-s['p'])@rotm(s['a'],s['deg']).T+s['p']
    return p
LM=dict(ear=pose_pt(lob,'head'),sh=pose_pt(hh,'trunk'),gt=pose_pt(gt,'leg'),ank=pose_pt(ank,'leg'))
print({k:v.round() for k,v in LM.items()})
