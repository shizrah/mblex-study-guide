exec(open('breath.py').read().split('ALL=')[0])
HEARTS=['Right atrium','Right ventricle','Left atrium','Left ventricle','Ascending aorta','Aortic arch','Superior vena cava','Pulmonary trunk']
COLON=['Ascending colon','Transverse colon','Descending colon','Sigmoid colon','Vermiform appendix','Free taenia','Mesocolic taenia','Omental taenia']
SI=['Duodenum','Jejunum']
SKEL=RIBS+CART+STER+TV+['Vertebra L1','Vertebra L2','Vertebra L3','Vertebra L4','Vertebra L5','Sacrum','Hip bone.r','Hip bone.l','Coccyx']
col={'Liver':0x8c3a2e,'Gallbladder':0x4d8a3f,'Stomach':0xd99a8c,'Spleen':0x7b3554,'Pancreas':0xe3be7a,'Oesophagus':0xd6948a,'Urinary bladder':0xdcb48c,'Kidney.l':0x9a3d38,'Kidney.r':0x9a3d38,'Ureter.l':0xdcb48c,'Ureter.r':0xdcb48c,'Suprarenal gland.l':0xd9a441,'Suprarenal gland.r':0xd9a441,'Renal pelvis.l':0xdcb48c,'Renal pelvis.r':0xdcb48c}
def it(lst):
    for k,x in enumerate(lst): x['id']=k+1
    return lst
A=it([dict(n=n,c=0xe9e1d0,r=0.6,o=0.18) for n in SKEL]+[dict(n=n,c=0xe7a49f,r=0.75,o=0.5) for n in LUNGS]+[dict(n=n,c=0xa24a3f if n in ('Right atrium','Right ventricle','Left atrium','Left ventricle') else (0x3e63b0 if ('vena' in n or 'ulmonary' in n) else 0xc8372d),r=0.55) for n in HEARTS]
   +[dict(n=n,c=col[n],r=0.5) for n in ('Liver','Gallbladder','Stomach','Spleen','Oesophagus','Urinary bladder')]+[dict(n=n,c=0xe3a593,r=0.55) for n in SI]+[dict(n=n,c=0xc98f74,r=0.55) for n in COLON])
B=it([dict(n=n,c=0xe9e1d0,r=0.6,o=0.18) for n in SKEL]+[dict(n=n,c=0xc8372d,o=0.5) for n in ('Abdominal aorta','Thoracic aorta')]+[dict(n=n,c=0x3e63b0,o=0.5) for n in ('Inferior vena cava (abdominal part)',)]
   +[dict(n=n,c=col[n],r=0.5) for n in ('Kidney.l','Kidney.r','Ureter.l','Ureter.r','Renal pelvis.l','Renal pelvis.r','Suprarenal gland.l','Suprarenal gland.r','Pancreas','Spleen','Urinary bladder')]+[dict(n='Duodenum',c=0xe3a593,r=0.55)])
V=[dict(id='org-front',**FRONT,width=520,items=A,focus=LUNGS+['Urinary bladder','Hip bone.r','Hip bone.l'],pad=0.03,ao=8),dict(id='org-deep',**FRONT,width=520,items=B,focus=LUNGS+['Urinary bladder','Hip bone.r','Hip bone.l'],pad=0.03,ao=8)]
save(V)
