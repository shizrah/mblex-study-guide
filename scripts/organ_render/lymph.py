exec(open('body.py').read())
LN=[n for n in BY if BY[n]['kind']=='lymph' and n not in ('Spleen','Left lobe of thymus','Right lobe of thymus','Palatine tonsil.r','Palatine tonsil.l') and not n.endswith('.g') and not n.endswith('.j') and not n.startswith('(') and BY[n]['tris']>20]
CERV=[n for n in LN if any(k in n for k in ('cervical','jugular','Jugulodigastric','Supraclavicular','Submandibular','Submental','Occipital','Mastoid','auricular','parotid','Pretracheal','Thyroid','Retropharyngeal','Mandibular','Bucinator','Nasolabial','Paratracheal cervical'))]
AXIL=[n for n in LN if 'axillary' in n or 'Brachial nodes' in n or 'Infraclavicular' in n or 'Interpectoral' in n]
ING=[n for n in LN if 'inguinal' in n]
VEINS=['Right brachiocephalic vein','Left brachiocephalic vein','Internal jugular vein.r','Internal jugular vein.l','Left subclavian vein','Right subclavian vein','Superior vena cava']
ORG=['Spleen','Left lobe of thymus','Right lobe of thymus','Palatine tonsil.r','Palatine tonsil.l']
SK=[n for n in SKIN if 'air' not in n and 'Urogenital' not in n]
UG=np.concatenate([verts(n) for n in ('Urogenital region.r','Urogenital region.l')])
SHORTS=[n for n in SK if any(k in n for k in ('Urogenital','Inguinal','Femoral triangle','Hip region','Gluteal','Anal','Sacral','Hypogastric'))]
GREEN=0x2f9a5c
P={}
hy=np.concatenate([verts(n) for n in SK if 'Hypogastric' in n]); y0=float(np.percentile(hy[:,1],5))
for n in SK:
    if 'Urogenital' in n: P[n]=[dict(p=[0,y0+4,0],s=[1,0.12,1])]
skin=[dict(n=n,c=(0x56697f if n in SHORTS else 0xdca783),r=0.85,o=(1 if n in SHORTS else 0.3),p=(n if 'Urogenital' in n else None)) for n in SK]
SUP=CERV+AXIL+ING+[n for n in LN if any(k in n for k in ('Cubital','Supratrochlear','popliteal'))]
top=[dict(n=n,c=0x3e63b0) for n in VEINS]+[dict(n=n,c=GREEN,r=0.5) for n in SUP]
for L in (skin,top):
    for k,x in enumerate(L): x['id']=k+1
PATCH=dict(p=[0,float(np.percentile(UG[:,1],2))-1,float((UG[:,2].min()+UG[:,2].max())/2)],n=[0,-1,0],u=[1,0,0],w=float(np.ptp(UG[:,0]))+6,h=float(np.ptp(UG[:,2]))+6,c=0x46586c,o=1)
V=[dict(id='lymph-skin',**FRONT,width=560,items=skin,poses=P,planes=[PATCH],pad=0.03,ao=8),dict(id='lymph-top',**FRONT,width=560,items=top,poses=P,focus=['x'],pad=0,ao=6)]
save(V)
print(len(LN),len(CERV),len(AXIL),len(ING))
