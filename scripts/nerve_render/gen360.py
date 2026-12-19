import json, math, sys, numpy as np
kind=sys.argv[1]   # nerve | muscle
import views as VV
V={v['id']:v for v in json.load(open('views.json'))}
if kind=='nerve':
    b=V['nrv-body']; fg=b['fg']; bg=b['bg']; pre='nrv-turn'; width=520; verts=VV.verts
else:
    from musmap import MUS, BONES, sid
    fg=[n for n in MUS if 'ascia' not in n and 'etinaculum' not in n]; bg=list(BONES); pre='mus-turn'; width=520; verts=VV.pts
    b=dict(focus=bg,ids={n:sid(n) for n in fg},width=width,pad=0.0)
P=verts(fg+bg) if kind=='nerve' else np.concatenate([verts(fg),verts(bg)])
cx=(P[:,0].min()+P[:,0].max())/2; cy=(P[:,1].min()+P[:,1].max())/2
ang=[math.radians(a) for a in range(0,360,30)]
hw=max(abs((P[:,0]-cx)*math.cos(t)-(P[:,1]-cy)*math.sin(t)).max() for t in ang)*1.04
z0,z1=P[:,2].min(),P[:,2].max(); m=0.02*(z1-z0); z0-=m; z1+=m
out=[]
for a in range(0,360,30):
    t=math.radians(a); cr=cx*math.cos(t)-cy*math.sin(t)
    v=dict(b); v.update(id=f'{pre}{a:03d}',dir=[math.sin(t),math.cos(t),0],up=[0,0,1],width=width,pad=0.0,box=[float(cr-hw),float(cr+hw),float(z0),float(z1)],fg=fg,bg=bg,focus=bg if kind=='muscle' else b['focus'])
    v['ids']=b['ids'] if kind=='nerve' else {n:sid(n) for n in fg}
    if kind=='muscle':
        T=[0xb8584e,0xd0745e,0x9a4540,0xc4604f,0xe08a70,0xa64f48,0xcf6b5a]
        v['col']={n:T[sum(map(ord,v['ids'][n] or 'x'))%len(T)] for n in fg}; v['aoFg']=12
    out.append(v)
json.dump(out,open('views360.json','w')); print(len(out),'views',round(hw),round(z1-z0))
