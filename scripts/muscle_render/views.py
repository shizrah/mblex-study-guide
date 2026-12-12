"""Views for the deep-muscle plates (and the ossicle and pelvis bone plates)."""
import json, re
from musmap import *
def R(ns): return [n for n in ns if not n.endswith('.l')]
def L(ns): return [n for n in ns if not n.endswith('.r')]
def by(ids, ns=MUS): return [n for n in ns if sid(n) in ids]
def bn(keys, ns=BONES): return [n for n in ns if any(k in n for k in keys)]
FRONT=dict(dir=[0,1,0],up=[0,0,1]); BACK=dict(dir=[0,-1,0],up=[0,0,1])
VIEW_L=dict(dir=[-1,0,0],up=[0,0,1])   # camera on the body's left, sees the left side / medial side of the right half
VIEW_R=dict(dir=[1,0,0],up=[0,0,1])    # camera on the body's right
VERT=bn(('Vertebra','Atlas (C1)','Axis (C2)','Sacrum','Coccyx'))
RIBS=[n for n in BONES if re.search(r'rib(\.[lr])?$',n) or 'Costal cartilage' in n or 'sternum' in n or 'Xiphoid' in n]
SKULL=bn(('Frontal bone','Parietal','Occipital bone','Temporal bone','Sphenoid','Ethmoid bone','Nasal bone','Lacrimal','Maxilla','Palatine','Zygomatic','Mandible','Vomer','Hyoid','concha'))
UPB=bn(('Clavicle','Scapula','Humerus','Radius','Ulna','metacarpal','finger of hand','Capitate','Hamate','Lunate','Pisiform','Scaphoid','Trapezi','Triquetrum'))
HAND=bn(('metacarpal','finger of hand','Capitate','Hamate','Lunate','Pisiform','Scaphoid','Trapezi','Triquetrum'))
LOB=bn(('Hip bone','Femur','Patella','Tibia','Fibula','Talus','Calcaneus','Navicular','Cuboid','cuneiform','metatarsal','finger of foot'))
PEL=bn(('Hip bone','Sacrum','Coccyx','Vertebra L'))
V=[]
def add(id,fg,bg,focus=None,**k): V.append(dict(id=id,fg=fg,bg=bg,focus=focus if focus is not None else bg,width=k.pop('width',560),pad=k.pop('pad',0.03),**k))
# 1 deep back: left half erector spinae + rotator cuff from behind; right half multifidus + quadratus lumborum
add('mus-deep-back',
    L(by({'mus-erector-spinae','mus-supraspinatus','mus-infraspinatus','mus-teres-minor','mus-teres-major','mus-levator-scapulae'}))+R(by({'mus-multifidus','mus-quadratus-lumborum','mus-supraspinatus','mus-infraspinatus','mus-teres-minor','mus-teres-major'})),
    VERT+RIBS+PEL+bn(('Scapula','Clavicle','Humerus','Occipital bone')), **BACK, width=560, focus=VERT+PEL+bn(('Scapula','Clavicle')))
# 2 shoulder from the front, ribs left out so the front of the scapula shows
add('mus-shoulder-front', R(by({'mus-subscapularis','mus-coracobrachialis','mus-supraspinatus','mus-biceps-brachii','mus-pectoralis-minor'})),
    R(bn(('Scapula','Clavicle','Humerus'))), **FRONT, width=520)
# 3 forearm back
FA=R(bn(('Humerus','Radius','Ulna')))+R(HAND)
add('mus-forearm-back', R(by({'mus-anconeus','mus-extensor-carpi-radialis-longus','mus-extensor-carpi-radialis-brevis','mus-extensor-digitorum','mus-extensor-carpi-ulnaris',
    'mus-abductor-pollicis-longus','mus-extensor-pollicis-brevis','mus-extensor-pollicis-longus','mus-brachioradialis'}))+R([n for n in MUS if base(n) in ('Extensor digiti minimi','Extensor indicis')]),
    FA, **BACK, width=440, focus=FA)
# 4 forearm deep front
add('mus-forearm-deep', R(by({'mus-flexor-digitorum-profundus','mus-flexor-pollicis-longus','mus-pronator-quadratus','mus-supinator','mus-brachialis'})),
    FA, **FRONT, width=440, focus=FA)
# 5 hand palm, 6 hand back
add('mus-hand-palm', R(by({'mus-abductor-pollicis-brevis','mus-flexor-pollicis-brevis','mus-opponens-pollicis','mus-adductor-pollicis','mus-abductor-digiti-minimi-hand','mus-palmar-interossei','mus-dorsal-interossei-hand'}))+R([n for n in MUS if base(n) in ('Flexor digiti minimi of hand','Opponens digiti minimi muscle of hand')]),
    R(HAND+bn(('Radius','Ulna'))), **FRONT, width=520, focus=R(HAND))
add('mus-hand-back', R(by({'mus-dorsal-interossei-hand','mus-abductor-digiti-minimi-hand','mus-abductor-pollicis-brevis'})),
    R(HAND+bn(('Radius','Ulna'))), **BACK, width=520, focus=R(HAND))
# 7 jaw from inside: right half of the skull cut at the midline, seen from the left
add('mus-jaw', R(by({'mus-medial-pterygoid','mus-lateral-pterygoid'})), SKULL+['Atlas (C1)','Axis (C2)','Vertebra C3'],
    **VIEW_R, width=600, focus=[n for n in SKULL if any(k in n for k in ('Mandible','Maxilla','Zygomatic bone.r','Temporal bone.r'))])
# 8 neck side (left side of the neck, sternocleidomastoid left out)
add('mus-neck-side', L(by({'mus-scalenes','mus-levator-scapulae','mus-splenius-capitis'})), [n for n in SKULL if not n.endswith('.r')]+VERT[:0]+bn(('Vertebra C','Atlas','Axis','Vertebra T1','Vertebra T2'))+L(bn(('Clavicle','Scapula','First rib','Second rib','Manubrium'))),
    **VIEW_L, width=560, box=None, focus=bn(('Vertebra C','Atlas','Axis'))+L(bn(('Clavicle','First rib')))+[n for n in SKULL if 'Mandible' in n or 'Occipital' in n or 'Temporal bone.l' in n])
# 9 trunk wall from the front: left side transversus abdominis + internal intercostals; right side the back wall
add('mus-trunk-deep', L(by({'mus-transversus-abdominis','mus-internal-intercostals'}))+by({'mus-diaphragm'})+R(by({'mus-psoas-major','mus-iliacus','mus-quadratus-lumborum'})),
    VERT+RIBS+PEL+bn(('Femur','Clavicle')), **FRONT, width=560, focus=VERT+PEL+RIBS)
# 10 deep hip from behind
add('mus-hip-deep', R(by({'mus-gluteus-minimus','mus-piriformis','mus-superior-gemellus','mus-obturator-internus','mus-inferior-gemellus','mus-quadratus-femoris','mus-obturator-externus'})),
    PEL+R(bn(('Femur',))), **BACK, width=520, focus=R(bn(('Hip bone',)))+['Sacrum','Coccyx'])
# 11 thigh deep front
add('mus-thigh-deep', R(by({'mus-vastus-intermedius','mus-vastus-lateralis','mus-vastus-medialis','mus-adductor-brevis','mus-adductor-magnus','mus-obturator-externus','mus-gracilis','mus-iliacus','mus-psoas-major'})),
    PEL+R(bn(('Femur','Patella','Tibia','Fibula'))), **FRONT, width=440, focus=R(bn(('Hip bone','Femur','Patella'))), pad=0.1)
# 12 deep calf from behind
add('mus-calf-deep', R(by({'mus-plantaris','mus-popliteus','mus-tibialis-posterior','mus-flexor-digitorum-longus','mus-flexor-hallucis-longus'})),
    R(bn(('Femur','Patella','Tibia','Fibula','Talus','Calcaneus','Navicular','Cuboid','cuneiform','metatarsal','finger of foot'))), **BACK, width=400, focus=R(bn(('Tibia','Fibula','Calcaneus'))), pad=0.06)
# 13 leg from the outside (right leg seen from its lateral side)
add('mus-leg-side', R(by({'mus-fibularis-longus','mus-fibularis-brevis','mus-tibialis-anterior','mus-extensor-digitorum-longus','mus-soleus','mus-gastrocnemius'})),
    R(bn(('Femur','Patella','Tibia','Fibula','Talus','Calcaneus','Navicular','Cuboid','cuneiform','metatarsal','finger of foot'))), **VIEW_R, width=440, focus=R(bn(('Tibia','Fibula','Calcaneus','metatarsal'))))
import numpy as np
def pts(ns):
    out=[]
    for n in ns:
        d=open('geo/stl/'+BY[n]['file'],'rb').read()[84:]
        out.append(np.frombuffer(d,dtype=[('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])['v'].reshape(-1,3)[::3])
    return np.concatenate(out)
P=pts(R(bn(('Radius','Ulna')))+R(HAND)); top=P[:,2].max()+70; bot=P[:,2].min()
for v in V:
    if v['id'] in ('mus-forearm-back','mus-forearm-deep'):
        x=P[:,0]*(-1 if v['dir'][1]<0 else 1); m=0.12*(x.max()-x.min())
        v['box']=[float(x.min()-m),float(x.max()+m),float(bot-15),float(top)]
for v in V:
    v['ids']={n:sid(n) for n in v['fg']}
    if v.get('box') is None: v.pop('box',None)
# bone plates
BID={'Hip bone':'bone-hip-bone','Sacrum':'bone-sacrum','Coccyx':'bone-coccyx','Femur':'bone-femur','Malleus':'bone-malleus','Incus':'bone-incus','Stapes':'bone-stapes'}
def bid(n):
    b=base(n)
    if b.startswith('Vertebra L'): return 'bone-lumbar-vertebrae'
    return BID.get(b)
fg=PEL+['Coccyx']+R(bn(('Femur',)))+L(bn(('Femur',)))
fg=list(dict.fromkeys(fg))
V.append(dict(id='bone-pelvis-back',fg=fg,bg=[],focus=PEL,width=600,pad=0.03,**BACK,kcol={'bone':0xe9e1d0},ids={n:bid(n) for n in fg}))
oss=['Malleus.r','Incus.r','Stapes.r']
OC={'Malleus.r':0xeadfc8,'Incus.r':0xd9c7a6,'Stapes.r':0xf1ead9}
import os
for nm,d in (('',[0,1,0]),):
    V.append(dict(id='bone-ossicles'+nm,fg=oss,bg=[],focus=oss,width=600,pad=0.08,dir=d,up=[0,0,1],ids={n:bid(n) for n in oss},aoFg=1,col=OC))
json.dump(V,open('views.json','w'))
print([(v['id'],len(v['fg']),len(v['bg'])) for v in V])
