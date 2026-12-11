from lib import *
BONES=['Scapula.r','Humerus.r','Clavicle.r']
SITS=[('Supraspinatus','Supraspinatus muscle.r',0xb8473d),('Infraspinatus','Infraspinatus muscle.r',0xa83f3a),('Teres minor','Teres minor muscle.r',0xc2574a),('Subscapularis','Subscapularis muscle.r',0xb04a40)]
def items(skip=()):
    it=[dict(n=n,c=0xe9e1d0,r=0.55) for n in BONES]+[dict(n=m,c=c,r=0.6) for _,m,c in SITS if m not in skip]
    for k,x in enumerate(it): x['id']=k+1
    return it
c,mn,mx=ctr(BONES)
box_z=(mx[2]-260, mx[2]+15)
V=[dict(id='rc-back',**BACK,width=600,items=items(),focus=['Scapula.r','Clavicle.r','Humerus.r'],pad=0.03,ao=8),
   dict(id='rc-front',**FRONT,width=600,items=items(),focus=['Scapula.r','Clavicle.r','Humerus.r'],pad=0.03,ao=8)]
save(V)
