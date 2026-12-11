from lib import *
from scipy.spatial import cKDTree
def contact(a,b,d=4.0):
    A=verts(a); B=np.concatenate([verts(x) for x in ([b] if isinstance(b,str) else b)])
    dist,_=cKDTree(B).query(A); return A[dist<d]
def sphere_fit(P):
    A=np.c_[2*P,np.ones(len(P))]; f=(P**2).sum(1); c,*_=np.linalg.lstsq(A,f,rcond=None); return c[:3], np.sqrt(c[3]+(c[:3]**2).sum())
for a,b in [('Femur.r','Hip bone.r'),('Ulna.r','Humerus.r'),('Atlas (C1)','Axis (C2)'),('First metacarpal bone.r','Trapezium bone.r'),('Scaphoid bone.r','Radius.r'),('Capitate bone.r','Hamate bone.r')]:
    P=contact(a,b); print(a,b,len(P), P.mean(0).round(1) if len(P) else None, sphere_fit(P) if len(P)>10 else '')
