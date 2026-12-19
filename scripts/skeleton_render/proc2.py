import json, os, numpy as np, cv2
from PIL import Image
S=json.load(open('structs.json'))
V={f'skel-r{a:03d}':{} for a in range(0,360,30)}
REPO=os.environ['REPO']
OUT=os.path.join(REPO,'data/images/bodyparts3d/')
import os; os.makedirs(OUT,exist_ok=True)
SMALL_FULL={'bone-scaphoid','bone-lunate','bone-triquetrum','bone-pisiform','bone-trapezium','bone-trapezoid','bone-capitate','bone-hamate','bone-navicular','bone-cuboid','bone-medial-cuneiform','bone-intermediate-cuneiform','bone-lateral-cuneiform','bone-hand-middle-phalanges','bone-foot-middle-phalanges','bone-foot-proximal-phalanges','bone-hyoid','bone-atlas','bone-axis','bone-lacrimal','bone-ethmoid','bone-sphenoid','bone-vomer','bone-inferior-nasal-concha','bone-palatine','bone-c3-c6','bone-c7'}
CFG0={'skel-front':(260,SMALL_FULL),'skel-back':(260,(SMALL_FULL|{'bone-patella'})-{'bone-c7','bone-c3-c6','bone-atlas','bone-axis'}),'skull-front':(300,{'bone-palatine','bone-occipital'}),'skull-side':(300,{'bone-palatine'}),'skull-base':(300,{'bone-parietal','bone-nasal','bone-ethmoid','bone-frontal'}),'spine-side':(80,set()),'hand':(80,set()),'foot':(80,set())}
CFG={k:(150,SMALL_FULL|{'bone-patella'}) for k in V}
res={}
for pid,v in V.items():
    idimg=np.array(Image.open(f'out/{pid}-ids.png').convert('RGB')).astype(int)
    idx=idimg[...,0]+256*idimg[...,1]-1  # -1 bg
    H,W=idx.shape
    minA,excl=CFG[pid]
    bone=np.full(idx.shape,'',dtype=object)
    regions={}; markers={}; areas={}
    byb={}
    for k in np.unique(idx):
        if k<0: continue
        s=S[k]
        if not s['bone'] or s['bone'] in excl: continue
        byb.setdefault(s['bone'],{}).setdefault(s['side'] or 'mid',[]).append(k)
    for b,sides in byb.items():
        allm=np.isin(idx,[k for ks in sides.values() for k in ks]).astype(np.uint8)
        # drop specks
        n,lab,st,_=cv2.connectedComponentsWithStats(allm,connectivity=8)
        keep=np.zeros_like(allm)
        for c in range(1,n):
            if st[c,cv2.CC_STAT_AREA]>=8: keep[lab==c]=1
        A=int(keep.sum())
        if A<minA: continue
        cs,hier=cv2.findContours(keep,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
        d=[]
        for c in cs:
            if cv2.contourArea(c)<3 and len(c)<4: continue
            a=cv2.approxPolyDP(c,0.8,True).reshape(-1,2)
            if len(a)<3: continue
            pts=[f"{x} {y}" for x,y in a]
            d.append('M'+' '.join([pts[0]]+['L'+pts[1]] if False else [pts[0]])+'L'+' '.join(pts[1:])+'Z')
        regions[b]=''.join(d)
        anchors=[]
        for side,ks in sides.items():
            m=(np.isin(idx,ks)&(keep>0)).astype(np.uint8)
            if m.sum()<max(minA//3,12): continue
            dt=cv2.distanceTransform(np.pad(m,1),cv2.DIST_L2,5)[1:-1,1:-1]
            ys,xs=np.nonzero(dt>=0.6*dt.max())
            cy,cx=np.argwhere(m).mean(0)
            k=np.argmin((ys-cy)**2+(xs-cx)**2); y,x=ys[k],xs[k]
            anchors.append([round(100*(x+.5)/W,2),round(100*(y+.5)/H,2)])
        anchors.sort()
        markers[b]=anchors; areas[b]=A
    # image
    im=Image.open(f'out/{pid}-beauty.png').convert('RGBA'); bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im)
    bg=bg.convert('RGB').resize((W,H),Image.LANCZOS); bg.save(OUT+pid+'.webp','WEBP',quality=80,method=6)
    res[pid]=dict(width=W,height=H,markers=markers,regions=regions,areas=areas)
    print(pid,W,H,os.path.getsize(OUT+pid+'.webp')//1024,'KB', 'regions',len(regions),'pathbytes',sum(len(x) for x in regions.values()))
    print('   ',sorted(areas.items(),key=lambda x:x[1])[:6])
json.dump(res,open('regions.json','w'))
