from lib import *
LUNGS=['Superior lobe of right lung','Middle lobe of right lung','Inferior lobe of right lung','Superior lobe of left lung','Inferior lobe of left lung']
AIR=['Trachea']+[n for n in BY if 'bronch' in n.lower() and BY[n]['kind']=='viscera' and 'segment' not in n.lower()]
RIBS=[n for n in BY if BY[n]['kind']=='bone' and (' rib.' in n)]
CART=[n for n in BY if n.startswith('Costal cartilage')]
STER=['Manubrium of sternum','Body of sternum','Xiphoid process','Clavicle.r','Clavicle.l']
TV=[f'Vertebra T{i}' for i in range(1,13)]+['Vertebra L1','Vertebra L2','Vertebra C7']
EI=['External intercostal muscles.r']
MUS=0xb5473f; BONE=0xe9e1d0
def it(lst):
    for k,x in enumerate(lst): x['id']=k+1
    return lst
L0=it([dict(n=n,c=0xe7a49f,r=0.75) for n in LUNGS]+[dict(n=n,c=0xe6d3bf) for n in AIR])
L1=it([dict(n='Diaphragm',c=MUS,r=0.6)])
L2=it([dict(n=n,c=BONE,r=0.55) for n in RIBS+STER+TV]+[dict(n=n,c=0xd9e0dc,r=0.5) for n in CART]+[dict(n=n,c=MUS,r=0.6) for n in EI])
ALL=L0+L1+L2
c,mn,mx=ctr(RIBS+['Diaphragm']+['Clavicle.r','Clavicle.l'])
box=None
V=[dict(id='br-all',**FRONT,width=760,items=it([dict(x) for x in ALL]),focus=RIBS+['Diaphragm','Clavicle.r','Clavicle.l'],pad=0.04)]
save(V)
