import json
from mapping import *
def R(ns): return [n for n in ns if not n.endswith('.l')]
def Lft(ns): return [n for n in ns if not n.endswith('.r')]
BR_R=[n for n in BRAIN if not n.endswith('.l')]
SMALL=('digital','cutaneous','Muscular branches','Communicating','Palmar branch','Dorsal branch','branch of','Genital','Femoral branch','Mental','Buccal','Meningeal','mylohyoid','Chorda','Lingual','Sympathetic nerves')
def rmul(ns,big=1.0,small=0.6):
    d={}
    for n in ns:
        b=base(n)
        if any(t in b for t in SMALL): d[n]=small
        if b in ('Sciatic nerve','Tibial nerve','Femoral nerve','Common fibular nerve'): d[n]=big*1.35
        if b in ('Median nerve','Ulnar nerve','Radial nerve','Vagus nerve (X)','Roots of brachial plexus') or 'trunk of brachial' in b or 'cord of brachial' in b: d[n]=big*1.1
    return d
LIMB_UP=[n for n in NERVES if 'Right upper limb' in BY[n]['colls']]
LIMB_LO=[n for n in NERVES if n.endswith('.r') and ('Right lower limb' in BY[n]['colls'] or base(n) in ('Iliohypogastric nerve','Ilio-inguinal nerve','Pudendal nerve','Genitofemoral nerve','Lateral femoral cutaneous nerve','Femoral nerve','Obturator nerve'))]
CRANIAL=['Olfactory tract.r','Olfactory tract.l']+[n for n in NERVES+GANG if ('Cranial nerves' in BY[n]['colls'] or base(n) in ('Chorda tympani',)) and 'Meningeal branch' not in n]
VERT=[n for n in BONES if 'ertebra' in n or n in ('Atlas (C1)','Axis (C2)','Sacrum','Coccyx')]
FRONT=dict(dir=[0,1,0],up=[0,0,1]); BACK=dict(dir=[0,-1,0],up=[0,0,1]); LEFT=dict(dir=[-1,0,0],up=[0,0,1])
UPB=[n for n in BONES if n.endswith('.r') and any(k in n for k in ('Clavicle','Scapula','Humerus','Radius','Ulna','metacarpal','finger of hand','Capitate','Hamate','Lunate','Pisiform','Scaphoid','Trapezi','Triquetrum'))]
LOB=[n for n in BONES if n.endswith('.r') and any(k in n for k in ('Hip bone','Femur','Patella','Tibia','Fibula','Talus','Calcaneus','Navicular','Cuboid','cuneiform','metatarsal','finger of foot'))]
SKULL=[n for n in BONES if any(k in n for k in ('Frontal bone','Parietal','Occipital bone','Temporal bone','Sphenoid','Ethmoid bone','Nasal bone','Lacrimal','Maxilla','Palatine','Zygomatic','Mandible','Vomer','Hyoid','concha'))]
import numpy as np
def verts(names):
    out=[]
    for n in names:
        m=BY[n]
        if m['kind']=='nerve': out.append(np.array([p for L in m['lines'] for p in L]))
        else:
            d=open('geo/stl/'+m['file'],'rb').read()[84:]
            out.append(np.frombuffer(d,dtype=[('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])['v'].reshape(-1,3)[::3])
    return np.concatenate(out)
from scipy.spatial import cKDTree
def clip_near(nerves, anchors, D):
    T=cKDTree(verts(anchors)); res={}
    for n in nerves:
        m=BY[n]
        if m['kind']!='nerve': continue
        segs=[]
        for L in m['lines']:
            P=np.array(L); d,_=T.query(P); cur=[]
            for p,ok in zip(L,d<D):
                if ok: cur.append(p)
                else:
                    if len(cur)>1: segs.append(cur)
                    cur=[]
            if len(cur)>1: segs.append(cur)
        res[n]=segs
    return res
PEL=[n for n in BONES if n in ('Hip bone.r','Hip bone.l','Sacrum','Coccyx','Vertebra L5','Vertebra L4')]
V=[]
FG_BODY=BRAIN+CORD+NERVES+GANG
V.append(dict(id='nrv-body',**FRONT,width=520,pad=0.02,focus=BONES,bg=BONES,fg=FG_BODY,r=2.3,rmul=rmul(FG_BODY,1,0.55),brainOne=True))
V.append(dict(id='nrv-body-back',**BACK,width=520,pad=0.02,focus=BONES,bg=BONES,fg=FG_BODY,r=2.3,rmul=rmul(FG_BODY,1,0.55),brainOne=True))
V.append(dict(id='nrv-brain-side',**LEFT,width=640,pad=0.03,focus=BRAIN,fg=BRAIN+CORD,zmin=1500,aoFg=8))
STEM=[n for n in BRAIN if sid(n) in ('nrv-midbrain','nrv-pons','nrv-medulla','nrv-diencephalon')]+['Optic chiasm.r','Optic chiasm.l']
V.append(dict(id='nrv-brain-base',dir=[0,0,1],up=[0,-1,0],width=600,pad=0.03,focus=BRAIN,fg=BRAIN+CRANIAL+['Optic chiasm.r','Optic chiasm.l','Optic tract.r','Optic tract.l'],r=1.25,rmul=rmul(CRANIAL,1,0.7),zmin=1520,aoFg=8,lines={k:v for k,v in clip_near(CRANIAL,STEM,14).items() if 'Olfactory' not in k}))
V.append(dict(id='nrv-brain-mid',**LEFT,width=640,pad=0.03,focus=BR_R,fg=BR_R+CORD,zmin=1500,clipX=0.3,aoFg=8))
HEAD=Lft(CRANIAL)+Lft(BRAIN)
V.append(dict(id='nrv-head',**LEFT,width=620,pad=0.03,focus=SKULL+['Vertebra C5','Vertebra C6','Atlas (C1)','Axis (C2)','Vertebra C3','Vertebra C4'],bg=SKULL+VERT,fg=HEAD+CORD,r=1.2,rmul=rmul(HEAD,1,0.7),zmin=1330))
BP=[n for n in R(NERVES) if 'Right upper limb' in BY[n]['colls']]
THX=[n for n in BONES if ('rib' in n.lower() or 'sternum' in n or 'Xiphoid' in n or n in VERT)]
V.append(dict(id='nrv-brachial',**FRONT,width=640,pad=0.0,focus=[],box=[-265,35,1240,1525],bg=UPB+THX,fg=BP+CORD,r=1.9,rmul=rmul(BP),zmin=1200,xmax=40))
V.append(dict(id='nrv-arm-front',**FRONT,width=480,pad=0.02,focus=UPB,bg=UPB,fg=R(LIMB_UP),r=2.0,rmul=rmul(LIMB_UP)))
V.append(dict(id='nrv-arm-back',**BACK,width=480,pad=0.02,focus=UPB,bg=UPB,fg=R(LIMB_UP),r=2.0,rmul=rmul(LIMB_UP)))
LUMB=LIMB_LO+['Sympathetic trunk.r']
V.append(dict(id='nrv-lumbar',**FRONT,width=460,pad=0.0,focus=[],box=[-175,90,430,1190],bg=LOB+PEL+[n for n in VERT]+[n for n in BONES if 'rib' in n.lower()],fg=LIMB_LO+CORD+[n for n in NERVES if base(n) in ('Cauda equina',)]+['Sympathetic trunk.r','Ganglia of sympathetic trunk.r'],r=2.0,rmul=rmul(LIMB_LO),zmin=600))
V.append(dict(id='nrv-leg-back',**BACK,width=380,pad=0.0,focus=[],box=[-10,175,420,1080],bg=LOB+PEL,fg=LIMB_LO,r=2.1,rmul=rmul(LIMB_LO)))
V.append(dict(id='nrv-calf-back',**BACK,width=400,pad=0.0,focus=[],box=[-15,165,0,560],bg=LOB,fg=LIMB_LO,r=2.1,rmul=rmul(LIMB_LO)))
V.append(dict(id='nrv-leg-front',**FRONT,width=400,pad=0.0,focus=[],box=[-165,15,0,560],bg=LOB,fg=LIMB_LO,r=2.1,rmul=rmul(LIMB_LO)))
SP=CORD+[n for n in NERVES+GANG if base(n) in ('Anterior root of spinal nerve','Posterior root of spinal nerve','Spinal ganglion','Sympathetic trunk','Ganglia of sympathetic trunk','Sympathetic nerves','Intercostal nerves','Cauda equina','Vagus nerve (X)')]
V.append(dict(id='nrv-sympathetic',dir=[-0.55,0.84,0],up=[0,0,1],width=400,pad=0.02,focus=VERT,bg=VERT+[n for n in BONES if 'rib' in n.lower() and 'artilage' not in n],fg=SP,r=1.3,rmul=rmul(SP,1,0.7)))
def only(ns, keep): return [n for n in ns if sid(n) in keep]
FRONT_LO={'nrv-iliohypogastric','nrv-ilioinguinal','nrv-genitofemoral','nrv-lateral-femoral-cutaneous','nrv-femoral','nrv-obturator','nrv-saphenous'}
LEGF={'nrv-common-fibular','nrv-superficial-fibular','nrv-deep-fibular','nrv-saphenous','nrv-femoral'}
LEGB={'nrv-superior-gluteal','nrv-sciatic','nrv-posterior-femoral-cutaneous','nrv-pudendal','nrv-tibial','nrv-common-fibular','nrv-sural','nrv-saphenous','nrv-obturator'}
ARMB={'nrv-radial','nrv-axillary','nrv-ulnar','nrv-suprascapular','nrv-dorsal-scapular','nrv-thoracodorsal','nrv-subscapular','nrv-brachial-plexus'}
for v in V:
    if v['id']=='nrv-lumbar': v['fg']=only(v['fg'],FRONT_LO|{'nrv-spinal-cord','nrv-sympathetic'})+[n for n in v['fg'] if base(n)=='Cauda equina']
    if v['id']=='nrv-leg-front': v['fg']=only(v['fg'],LEGF)
    if v['id'] in ('nrv-leg-back','nrv-calf-back'): v['fg']=only(v['fg'],LEGB)
    if v['id']=='nrv-arm-back': v['fg']=only(v['fg'],ARMB)
    if v['id']=='nrv-sympathetic':
        v['fg']=[n for n in v['fg'] if base(n)!='Intercostal nerves']
        v['focus']=[n for n in VERT if n.startswith('Vertebra T') or n.startswith('Vertebra L')]
        v['bg']=VERT+[n for n in BONES if 'rib' in n.lower() and 'artilage' not in n]
for v in V:
    v['col']={n:0xe8c3b2 for n in v['fg'] if n.startswith('Olfactory tract')}
for v in V:
    v['ids']={n:sid(n) for n in v['fg']}
    if v.pop('brainOne',False):
        for n in BRAIN: v['ids'][n]='nrv-brain'
        for n in v['fg']:
            if (v['ids'][n] or '').startswith('nrv-cn-') and v['ids'][n]!='nrv-cn-vagus': v['ids'][n]=None
    if v['id']=='nrv-brain-side':
        for n in v['fg']:
            if v['ids'][n] in ('nrv-midbrain','nrv-pons','nrv-medulla','nrv-brainstem-other'): v['ids'][n]='nrv-brainstem'
    if v.get('box') is None: v.pop('box',None)
json.dump(V,open('views.json','w'))
print([ (v['id'],len(v['fg'])) for v in V])
