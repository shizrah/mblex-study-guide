exec(open('joints.py').read().split("for a,b in")[0])
def rotm(axis,deg):
    k=np.array(axis,float); k/=np.linalg.norm(k); th=np.radians(deg)
    K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(th)*K+(1-np.cos(th))*K@K
def apply(V,chain):
    for s in chain: V=(V-s['p'])@rotm(s['a'],s['deg']).T+s['p']
    return V
def basis(dir,up):
    d=np.array(dir,float); d/=np.linalg.norm(d); u=np.array(up,float); r=np.cross(d,u); r/=np.linalg.norm(r); u2=np.cross(r,d); return r,u2
HAND=[n for n in BY if n.endswith('.r') and BY[n]['kind']=='bone' and any(k in n for k in ('metacarpal','finger of hand','Capitate','Hamate','Lunate','Pisiform','Scaphoid','Trapezi','Triquetrum'))]
CARP=[n for n in HAND if not ('metacarpal' in n or 'finger' in n)]
BONE=0xe9e1d0; HI=0xe8c48a; FADE=0xd8d2c8
fem_c,_=sphere_fit(contact('Femur.r','Hip bone.r'))
elb_c,_=sphere_fit(contact('Ulna.r','Humerus.r'))
ax=verts('Axis (C2)'); dens=ax[ax[:,2]>ax[:,2].max()-10].mean(0)
cmc=contact('First metacarpal bone.r','Trapezium bone.r').mean(0)
m1=verts('First metacarpal bone.r'); 
# long axis of metacarpal 1 via PCA
u,s_,vt=np.linalg.svd(m1-m1.mean(0)); m1ax=vt[0]
rc,_=sphere_fit(contact('Scaphoid bone.r','Radius.r'))
J={}
J['ball']=dict(dir=[0,1,0],up=[0,0,1],fixed=['Hip bone.r'],mov=['Femur.r'],chain=lambda a:[dict(p=fem_c,a=[0,1,0],deg=a)],angles=[0,10,20],R=(110,150))
J['hinge']=dict(dir=[1,0,0],up=[0,0,1],fixed=['Humerus.r'],mov=['Ulna.r','Radius.r'],chain=lambda a:[dict(p=elb_c,a=[1,0,0],deg=a)],angles=[0,-45,-95],R=(120,280))
J['pivot']=dict(dir=[0,0.35,-1],up=[0,-1,0.35],fixed=['Axis (C2)'],mov=['Atlas (C1)'],chain=lambda a:[dict(p=dens,a=[0,0,1],deg=a)],angles=[0,18,-18],R=(60,60))
J['saddle']=dict(dir=[0.6,1,0.1],up=[0,0,1],fixed=['Trapezium bone.r','Scaphoid bone.r','Trapezoid bone.r','Second metacarpal bone.r','Capitate bone.r','Lunate bone.r'],mov=['First metacarpal bone.r'],chain=lambda a:[dict(p=cmc,a=np.cross(m1ax,[0,1,0]),deg=a)],angles=[0,12,-12],R=(45,80))
J['condyloid']=dict(dir=[1,0,0],up=[0,0,1],fixed=['Radius.r','Ulna.r'],mov=HAND,chain=lambda a:[dict(p=rc,a=[1,0,0],deg=a)],angles=[0,40,-40],R=(70,220))
J['plane']=dict(dir=[0,1,0],up=[0,0,1],fixed=[n for n in CARP if n!='Capitate bone.r'],mov=['Capitate bone.r'],chain=lambda a:[dict(p=[0,0,0],a=[0,0,1],deg=0)],angles=[0],R=(60,60))
V=[]
for k,j in J.items():
    r,u=basis(j['dir'],j['up'])
    pts=[]
    piv=np.array(j['chain'](0)[0]['p'],float) if k!='plane' else verts('Capitate bone.r').mean(0)
    for a in j['angles']:
        for n in j['fixed']:
            q=verts(n)[::5]; pts.append(q[np.linalg.norm(q-piv,axis=1)<j['R'][0]])
        for n in j['mov']:
            q=apply(verts(n)[::5],[dict(s,p=np.array(s['p'],float)) for s in j['chain'](a)]); pts.append(q[np.linalg.norm(q-piv,axis=1)<j['R'][1]])
    P=np.concatenate(pts)
    X=P@r; Y=P@u; pad=0.06*max(np.ptp(X),np.ptp(Y))
    box=[float(X.min()-pad),float(X.max()+pad),float(Y.min()-pad),float(Y.max()+pad)]
    for fi,a in enumerate(j['angles']):
        ch=[dict(p=[float(x) for x in s['p']],a=[float(x) for x in s['a']],deg=float(s['deg'])) for s in j['chain'](a)]
        items=[dict(n=n,c=BONE,r=0.55) for n in j['fixed']]+[dict(n=n,c=HI,r=0.5,p='m') for n in j['mov']]
        for q,x in enumerate(items): x['id']=q+1
        V.append(dict(id=f'jt-{k}-{fi}',dir=j['dir'],up=j['up'],width=420,items=items,poses={'m':ch},box=box,pad=0,ao=6))
save(V)
print(len(V))
