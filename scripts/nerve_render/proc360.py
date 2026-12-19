import json, os, sys, numpy as np, cv2
from PIL import Image
from comp import comp
V={v['id']:v for v in json.load(open(os.environ.get('VIEWS','views.json')))}
REPO=os.environ['REPO']
OUT=os.path.join(REPO,'data/images/zanatomy/'); os.makedirs(OUT,exist_ok=True)
# per plate: (min visible px of the structure, dilation px, ids left out)
BODYF={'nrv-brain','nrv-spinal-cord','nrv-cn-vagus','nrv-sympathetic','nrv-brachial-plexus','nrv-intercostal','nrv-axillary','nrv-musculocutaneous','nrv-radial','nrv-median','nrv-ulnar','nrv-femoral','nrv-obturator','nrv-lateral-femoral-cutaneous','nrv-saphenous','nrv-common-fibular','nrv-superficial-fibular','nrv-deep-fibular','nrv-iliohypogastric'}
BODYB={'nrv-brain','nrv-spinal-cord','nrv-brachial-plexus','nrv-intercostal','nrv-axillary','nrv-radial','nrv-ulnar','nrv-median','nrv-superior-gluteal','nrv-sciatic','nrv-posterior-femoral-cutaneous','nrv-tibial','nrv-common-fibular','nrv-sural','nrv-suprascapular'}
ALLOW={'nrv-body':BODYF,'nrv-body-back':BODYB}
CFG={'nrv-body':(80,5,set()),'nrv-body-back':(80,5,set()),'nrv-brain-side':(300,0,set()),'nrv-brain-base':(40,3,set()),'nrv-brain-mid':(150,0,set()),
 'nrv-head':(60,5,set()),'nrv-brachial':(60,5,set()),'nrv-arm-front':(60,5,set()),'nrv-arm-back':(60,5,set()),'nrv-lumbar':(60,5,set()),
 'nrv-leg-back':(60,5,set()),'nrv-calf-back':(60,5,set()),'nrv-leg-front':(60,5,set()),'nrv-sympathetic':(60,5,set())}
for a in range(0,360,30):
    ALLOW[f'nrv-turn{a:03d}']=BODYF|BODYB; CFG[f'nrv-turn{a:03d}']=(70,5,set())
res={}
only=sys.argv[1:] or list(V)
for pid in only:
    v=V[pid]; minA,D,excl=CFG[pid]
    im=np.array(Image.open(f'out/{pid}-ids.png').convert('RGB')).astype(int)
    idx=im[...,0]+256*im[...,1]-1
    H,W=idx.shape
    names=v['fg']; ids=v['ids']
    uid=sorted({ids[n] for n in names if ids.get(n) and ids[n] not in excl and not ids[n].endswith('-other') and (pid not in ALLOW or ids[n] in ALLOW[pid])})
    U={u:i+1 for i,u in enumerate(uid)}
    lab=np.zeros((H,W),np.int32); sidep=np.zeros((H,W),np.int8)
    for k in np.unique(idx):
        if k<0: continue
        n=names[k]; u=ids.get(n)
        if u in U:
            msk=idx==k; lab[msk]=U[u]; sidep[msk]=1 if n.endswith('.r') else 2 if n.endswith('.l') else 0
    # drop specks per id
    for u,i in U.items():
        m=(lab==i).astype(np.uint8); n_,cc,st,_=cv2.connectedComponentsWithStats(m,connectivity=8)
        for c in range(1,n_):
            if st[c,cv2.CC_STAT_AREA]<8: lab[cc==c]=0
    core=lab.copy()
    if D>0:
        inv=(lab==0).astype(np.uint8)
        dist,lbl=cv2.distanceTransformWithLabels(inv,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
        # map each label index to the seed pixel value
        seeds=np.zeros(lbl.max()+1,np.int32)
        ys,xs=np.nonzero(inv==0); seeds[lbl[ys,xs]]=lab[ys,xs]
        grow=(inv==1)&(dist<=D)
        lab=np.where(grow,seeds[lbl],lab)
    regions={}; markers={}; areas={}
    for u,i in U.items():
        cm=(core==i); A=int(cm.sum())
        if A<minA: continue
        keep=(lab==i).astype(np.uint8)
        cs,_=cv2.findContours(keep,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
        d=[]
        for c in cs:
            a=cv2.approxPolyDP(c,0.9,True).reshape(-1,2)
            if len(a)<3: continue
            d.append('M'+' '.join(f'{x} {y}' if j==0 else f'L{x} {y}' for j,(x,y) in enumerate(a)).replace(' L','L')+'Z')
        regions[u]=''.join(d)
        anchors=[]
        for sd in (1,2,0):
            m=(cm&(sidep==sd)).astype(np.uint8)
            if m.sum()<max(minA//3,12): continue
            # biggest component on this side
            n_,cc,st,_=cv2.connectedComponentsWithStats(m,connectivity=8)
            c=1+int(np.argmax(st[1:,cv2.CC_STAT_AREA])); m=(cc==c).astype(np.uint8)
            dt=cv2.distanceTransform(np.pad(m,1),cv2.DIST_L2,5)[1:-1,1:-1]
            ys,xs=np.nonzero(dt>=0.7*dt.max()); cy,cx=np.argwhere(m).mean(0)
            k=np.argmin((ys-cy)**2+(xs-cx)**2); y,x=ys[k],xs[k]
            anchors.append([round(100*(x+.5)/W,2),round(100*(y+.5)/H,2)])
        anchors.sort(); markers[u]=anchors; areas[u]=A
    img=comp(pid); img.save(OUT+pid.replace('nrv-','')+'.webp','WEBP',quality=84,method=6)
    res[pid]=dict(width=W,height=H,markers=markers,regions=regions,areas=areas)
    print(pid,W,H,os.path.getsize(OUT+pid.replace('nrv-','')+'.webp')//1024,'KB regions',len(regions),'pathKB',sum(len(x) for x in regions.values())//1024,
          'dropped',[u for u in U if u not in regions])
old=json.load(open('regions360.json')) if os.path.exists('regions360.json') else {}
old.update(res); json.dump(old,open('regions360.json','w'))
