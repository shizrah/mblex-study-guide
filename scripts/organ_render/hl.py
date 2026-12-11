exec(open('heart.py').read().split("\nV=[")[0])
LUNGS=['Superior lobe of right lung','Middle lobe of right lung','Inferior lobe of right lung','Superior lobe of left lung','Inferior lobe of left lung']
PAB=[n for n in BY if BY[n]['kind']=='cardio' and ('artery of right lung' in n or 'artery of left lung' in n or 'lobar artery' in n)]
PVB=[n for n in BY if BY[n]['kind']=='cardio' and ('vein of right lung' in n or 'vein of left lung' in n)]
AIR=['Trachea']+[n for n in BY if 'bronch' in n.lower() and BY[n]['kind']=='viscera' and 'segment' not in n.lower()]

def items(lo):
    it=[]
    for n in HEART: it.append(dict(n=n,c=MYO,r=0.55))
    for n in COR: it.append(dict(n=n,c=RED if 'artery' in n else BLUE))
    for n in ART+PV+PVB: it.append(dict(n=n,c=RED))
    for n in PA+VC+PAB: it.append(dict(n=n,c=BLUE))
    for n in AIR: it.append(dict(n=n,c=0xe6d3bf))
    for n in LUNGS: it.append(dict(n=n,c=0xe9a3a0,o=lo,r=0.8))
    for k,x in enumerate(it): x['id']=k+1
    return it
V=[dict(id='heartlung',**FRONT,width=900,items=items(0.3),focus=LUNGS+['Superior vena cava'],pad=0.03,ao=10)]
save(V)
import json as J, os
def lungitems():
    it=[]
    for n in PV+PVB: it.append(dict(n=n,c=RED))
    for n in PA+PAB: it.append(dict(n=n,c=BLUE))
    for n in AIR: it.append(dict(n=n,c=0xe6d3bf))
    for n in LUNGS: it.append(dict(n=n,c=0xeaa5a0,o=0.38,r=0.8))
    for k,x in enumerate(it): x['id']=k+1
    return it
def heartitems():
    it=[]
    for n in HEART: it.append(dict(n=n,c=MYO,r=0.55))
    for n in COR: it.append(dict(n=n,c=RED if 'artery' in n else BLUE))
    for n in ART+PV: it.append(dict(n=n,c=RED))
    for n in PA+VC: it.append(dict(n=n,c=BLUE))
    for k,x in enumerate(it): x['id']=k+1
    return it
info=J.load(open('out/heartlung-info.json'))
V=[dict(id='hl-lung',**FRONT,width=900,items=lungitems(),box=info['box'],pad=0,ao=10),
   dict(id='hl-heart',**FRONT,width=900,items=heartitems(),box=info['box'],pad=0,ao=8)]
save(V)
