import json
REPO='/home/user/mblex-study-guide'
ZCRED="Rendered for this guide from the Z-Anatomy 3D model (Gauthier Kervyn and Marcin Zielinski, CC BY-SA 4.0), which builds on BodyParts3D (© The Database Center for Life Science, CC BY-SA 2.1 Japan). Changes: {}. This image is shared under CC BY-SA 4.0."
def update(did, **kw):
    p=f'{REPO}/data/diagrams.json'; s=open(p).read(); D=json.loads(s)
    for d in D['diagrams']:
        if d['id']==did:
            if 'changes' in kw: kw['credit']=ZCRED.format(kw.pop('changes'))
            if 'add_sources' in kw:
                have={x['id'] for x in d['sources']}
                d['sources']=[x for x in d['sources'] if x['id'] not in kw.get('drop_sources',[])]+[x for x in kw.pop('add_sources') if x['id'] not in have]
                kw.pop('drop_sources',None)
            d.update(kw); break
    else:
        kw.setdefault('id',did); 
        if 'changes' in kw: kw['credit']=ZCRED.format(kw.pop('changes'))
        if 'add_sources' in kw: kw['sources']=kw.pop('add_sources')
        D['diagrams'].append(kw)
    open(p,'w').write(json.dumps(D,indent=1,ensure_ascii=False)+'\n')
