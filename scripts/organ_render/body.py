from lib import *
SKIN=[n for n in BY if BY[n]['kind']=='skin' and n not in ('Regions of human body.g','Pubic hairs')]
def skinitems(col=0xe8b996):
    it=[dict(n=n,c=(0x4a3426 if 'Hair' in n or 'hairs' in n.lower() or 'Eyebrow' in n else col),r=0.65) for n in SKIN]
    for k,x in enumerate(it): x['id']=k+1
    return it
BAD=('fascia','bursa','sheath','Septum','septum','Fascia','Investing','layer of','Tendinous arch','tract','ligament','Ligament')
MUSC=[n for n in BY if BY[n]['kind']=='muscle' and not n.endswith('.g') and not any(b in n for b in BAD) and not n.startswith('(')]
BONES_ALL=[n for n in BY if BY[n]['kind']=='bone' and not n.endswith('.g') and 'Sinus' not in n and 'cells of' not in n]
def ecorche(mcol=0xb24a40,bcol=0xe9e1d0, exclude=()):
    it=[dict(n=n,c=bcol,r=0.55) for n in BONES_ALL if n not in exclude]+[dict(n=n,c=(0xe8e0d0 if ('aponeurosis' in n.lower() or 'tendon' in n.lower() or 'Linea' in n) else mcol),r=0.6) for n in MUSC if n not in exclude]
    for k,x in enumerate(it): x['id']=k+1
    return it
