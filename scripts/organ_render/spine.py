from lib import *
LV=['Atlas (C1)','Axis (C2)']+[f'Vertebra C{i}' for i in range(3,8)]+[f'Vertebra T{i}' for i in range(1,13)]+[f'Vertebra L{i}' for i in range(1,6)]
short={n:(n.split('(')[1][:-1] if '(' in n else n.split()[-1]) for n in LV}
cent={n:verts(n).mean(0) for n in LV}
DISC={}
for n in BY:
    if n.startswith('Intervertebral disc'):
        up,lo=n.split()[-1].split('-'); 
        lo_n=[v for v in LV if short[v]==lo]; DISC[n]=lo_n[0] if lo_n else None  # attach disc to vertebra below; L5-S1 -> sacrum (None)
def chains(delta, axis):
    """delta: {short: deg}; vertebra chain = rotations at its own centre and all below it (child first)."""
    out={}
    order=LV[::-1]  # L5 .. C1
    for i,n in enumerate(order):
        ch=[]
        for m in order[:i+1][::-1]:
            d=delta.get(short[m],0)
            if d: ch.append(dict(p=cent[m].tolist(),a=axis,deg=float(d)))
        out[n]=ch
    return out
def items(ch):
    it=[dict(n='Sacrum',c=0xe9e1d0,r=0.55),dict(n='Coccyx',c=0xe9e1d0,r=0.55)]
    for n in LV: it.append(dict(n=n,c=0xe9e1d0,r=0.55,p=n))
    for d,v in DISC.items(): it.append(dict(n=d,c=0x9fb7c9,r=0.5,p=v) if v else dict(n=d,c=0x9fb7c9,r=0.5))
    for k,x in enumerate(it): x['id']=k+1
    return it
SIDE=dict(dir=[1,0,0],up=[0,0,1])
def T(a,b,v): return {f'T{i}':v for i in range(a,b+1)}
def Lr(a,b,v): return {f'L{i}':v for i in range(a,b+1)}
def C(a,b,v): return {f'C{i}':v for i in range(a,b+1)}
# rotation about +x: positive deg moves anterior(-y) parts up? sign chosen by test
kyph={**T(3,10,3.6),**C(3,7,-3.0)}
lord={**Lr(1,5,-3.4),**T(9,12,1.8)}
scol={**T(2,6,4.5),**T(7,11,-4.5),**T(12,12,-3),**Lr(1,3,-3.5),**Lr(4,5,4)}
EXT=[]
V=[]
def rotm(axis,deg):
    k=np.array(axis,float); k/=np.linalg.norm(k); th=np.radians(deg)
    K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(th)*K+(1-np.cos(th))*K@K
def posed(ch):
    out=[verts('Sacrum')[::7],verts('Coccyx')[::7]]
    for n in LV:
        q=verts(n)[::7]
        for st in ch[n]: q=(q-st['p'])@rotm(st['a'],st['deg']).T+st['p']
        out.append(q)
    return np.concatenate(out)
for nm,dl,ax,view in (('normal',{},[1,0,0],SIDE),('kyph',kyph,[1,0,0],SIDE),('lord',lord,[1,0,0],SIDE),('scol',scol,[0,1,0],BACK)):
    ch=chains(dl,ax); Q=posed(ch); d=np.array(view['dir'],float); u=np.array(view['up'],float); r=np.cross(d,u)
    X=Q@r; Y=Q@u; cx=(X.min()+X.max())/2; cy=(Y.min()+Y.max())/2; hw=150; hh=380
    V.append(dict(id=f'sp-{nm}',**view,width=300,items=items(ch),poses=ch,box=[float(cx-hw),float(cx+hw),float(cy-hh),float(cy+hh)],pad=0,ao=6))
save(V)
