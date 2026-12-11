from lib import *
HEART=['Right atrium','Right ventricle','Left atrium','Left ventricle']
VALVES=[n for n in BY if 'leaflet' in n and BY[n]['kind']=='cardio']
PAP=[n for n in BY if 'papillary muscle of' in n]
ART=['Ascending aorta','Aortic arch','Brachiocephalic trunk','Right common carotid artery','Left common carotid artery','Right subclavian artery','Left subclavian artery','Thoracic aorta']
PA=['Pulmonary trunk','Bifurcation of pulmonary trunk','Left pulmonary artery','Right pulmonary artery']
PV=['Right superior pulmonary vein','Right inferior pulmonary vein','Left superior pulmonary vein','Left inferior pulmonary vein']
VC=['Superior vena cava','Inferior vena cava (thoracic part)']
COR=['Right coronary artery','Circumflex artery of heart','Anterior interventricular artery','Left coronary artery','Great cardiac vein','Coronary sinus','Middle cardiac vein']


MYO=0xa24a3f; RED=0xc8372d; BLUE=0x3e63b0; VAL=0xeadcc4
def items(cut):
    it=[]
    for n in HEART: it.append(dict(n=n,c=MYO,g='h',r=0.55))
    for n in ART: it.append(dict(n=n,c=RED,g='v'))
    for n in PA: it.append(dict(n=n,c=BLUE,g='v'))
    for n in PV: it.append(dict(n=n,c=RED,g='v'))
    for n in VC: it.append(dict(n=n,c=BLUE,g='v'))
    if cut:
        for n in VALVES+PAP: it.append(dict(n=n,c=VAL,g='x'))
    else:
        for n in COR: it.append(dict(n=n,c=RED if 'artery' in n else BLUE,g='c'))
    for k,x in enumerate(it): x['id']=k+1
    return it
V=[dict(id='heart-ext',**FRONT,width=700,items=items(False),focus=HEART+ART[:3]+PA+VC,pad=0.04),
   dict(id='heart-cut',**FRONT,width=700,items=items(True),focus=HEART+ART[:3]+PA+VC,pad=0.04,clip=[dict(n=[0,1,0],d=28,only=['h','v'])])]
save(V)
