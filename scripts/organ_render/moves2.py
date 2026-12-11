exec(open('moves.py').read())
def build(k,m):
    V=[]; r,u=basis(m['dir'],m['up']); piv=np.array(m['piv'],float); pts=[]
    frames=[]
    for t in m['frames']:
        if m['mov']=='spine':
            g,ch=spine_groups(t); movs={gk:(names,ch[gk]) for gk,names in g.items()}
        else:
            chs=m['ch'](t); movs={gk:(names,chs[gk]) for gk,names in m['mov'].items()}
        frames.append(movs)
        for n in m['ctx']:
            q=verts(n)[::6]; pts.append(q[np.linalg.norm(q-piv,axis=1)<m['rad'][0]])
        for gk,(names,ch) in movs.items():
            for n in names:
                q=apply(verts(n)[::6],[dict(s,p=np.array(s['p'])) for s in ch]); pts.append(q[np.linalg.norm(q-piv,axis=1)<m['rad'][1]])
    P=np.concatenate(pts); X=P@r; Y=P@u; pad=0.05*max(np.ptp(X),np.ptp(Y))
    box=[float(X.min()-pad),float(X.max()+pad),float(Y.min()-pad),float(Y.max()+pad)]
    for fi,movs in enumerate(frames):
        items=[dict(n=n,c=FADE if k in ('abd','circ','lat') else BONE,r=0.55) for n in m['ctx']]
        poses={}
        for gk,(names,ch) in movs.items():
            poses[gk]=ch
            items+=[dict(n=n,c=HI,r=0.5,p=gk) for n in names]
        for q,x in enumerate(items): x['id']=q+1
        V.append(dict(id=f'mv-{k}-{fi}',dir=m['dir'],up=m['up'],width=400,items=items,poses=poses,box=box,pad=0,ao=6))
    return V
V=[]
for k,m in M.items(): V+=build(k,m)
save(V); print(len(V))
