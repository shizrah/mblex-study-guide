from lib import *
exec(open('breath.py').read().split('ALL=')[0])
import numpy as np
HEARTS=['Right atrium','Right ventricle','Left atrium','Left ventricle','Ascending aorta','Aortic arch','Superior vena cava','Pulmonary trunk','Brachiocephalic trunk','Left common carotid artery','Left subclavian artery','Right common carotid artery','Right subclavian artery']
dia=verts('Diaphragm'); zmin=dia[:,2].min()
lung=np.concatenate([verts(n) for n in LUNGS]); apex=lung[:,2].max()
poses={}; 
def ribpose(r,t):
    V=verts(r); head=V[np.argmin(np.abs(V[:,0]))] if False else None
    # head: point nearest the spine (min |x|) among posterior half
    post=V[V[:,1]>V[:,1].min()+0.6*(V[:,1].max()-V[:,1].min())]
    head=post[np.argmin(np.abs(post[:,0]))]
    ant=V[np.argmin(V[:,1])]
    ax=ant-head; ax=ax/np.linalg.norm(ax)
    lat=V[np.argmax(np.abs(V[:,0]))]
    def rot(p,deg):
        th=np.radians(deg); k=ax; v=p-head
        return head+v*np.cos(th)+np.cross(k,v)*np.sin(th)+k*np.dot(k,v)*(1-np.cos(th))
    sgn=1 if rot(lat,3)[2]>lat[2] else -1
    return [dict(p=head.tolist(),a=ax.tolist(),deg=float(sgn*5*t))]
def frame(t):
    P={}; items=[]
    for x in L0:
        P['lung']=[dict(p=[0,0,float(apex)],s=[1+0.03*t,1+0.02*t,1+0.083*t])]
        items.append(dict(x,p='lung'))
    P['dia']=[dict(p=[0,0,float(zmin)],s=[1,1,1-0.10*t])]
    items.append(dict(L1[0],p='dia'))
    for x in L2:
        n=x['n']; y=dict(x,g='cage')
        if n.startswith('Vertebra L'): continue
        if ' rib.' in n: P[n]=ribpose(n,t); y['p']=n
        elif n.startswith('Costal cartilage of '):
            rib=n.replace('Costal cartilage of ','').replace(' rib',' rib'); rib=rib[0].upper()+rib[1:]
            if rib in BY: 
                P.setdefault(rib,ribpose(rib,t)); y['p']=rib
        elif n.startswith('External intercostal'):
            P['ei']=[dict(p=[0,0,0],s=[1,1,1])]
        items.append(y)
    for n in HEARTS: items.append(dict(n=n,c=0xa24a3f if n in ('Right atrium','Right ventricle','Left atrium','Left ventricle') else (0x3e63b0 if ('vena' in n or 'ulmonary trunk' in n) else 0xc8372d),r=0.55))
    for k,x in enumerate(items): x['id']=k+1
    return items,P
info=json.load(open('out/br-all-info.json'))
V=[]
for k,t in enumerate((0,0.5,1)):
    items,P=frame(t)
    V.append(dict(id=f'br-f{k}',**FRONT,width=760,items=items,poses=P,box=info['box'],pad=0,clip=[dict(n=[0,1,0],d=30,only=['cage'])],ao=10))
save(V)
